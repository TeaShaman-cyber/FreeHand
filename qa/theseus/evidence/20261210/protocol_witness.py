"""Independent offline Freehand Chat stream and accounting witnesses."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path.cwd()
sys.path[:0]=[str(ROOT/"tests"),str(ROOT/"src")]
from fakes import make_session, load_runtime

def frame(delta=None, finish=None):
    return b"data: "+json.dumps({"choices":[{"index":0,"delta":delta or {},
        "finish_reason":finish}]}).encode()+b"\n\n"

END=b"data: [DONE]\n\n"
USAGE=b'data: {"choices":[],"usage":{"prompt_tokens":100,"completion_tokens":12,"total_tokens":112}}\n\n'
TEXT=frame({"content":"Fixture output."})
STOP=frame(finish="stop")
cases={
    "normal":TEXT+STOP+USAGE+END,
    "missing_done_and_usage":TEXT+STOP,
    "done_without_finish":TEXT+USAGE+END,
    "malformed_json_frame":TEXT+b"data: {broken-json\n\n"+STOP+USAGE+END,
    "complete_without_usage":TEXT+STOP+END,
    "truncated_without_finish_or_done":TEXT,
}
rows=[]
with tempfile.TemporaryDirectory() as td:
    for name,raw in cases.items():
        h=make_session(Path(td)/name,"http://127.0.0.1:9/v1",provider="openai-chat",
                       model="synthetic",auth="none")
        a=load_runtime(h).Agent(h)
        a.start()
        row={"case":name,"wire_sha256":hashlib.sha256(raw).hexdigest(),
             "wire_utf8":raw.decode()}
        try:
            resp=a.provider.read_stream(io.BytesIO(raw),a)
            a.account(resp)
            row.update(status=resp["status"],content=resp["output"]["content"],
                       usage=resp["usage"],cost_known=a.meta["cost_known"],
                       cost_usd=a.meta["cost_usd"],model_calls=a.meta["model_calls"])
        except Exception as exc:
            row.update(status="rejected",exception=type(exc).__name__)
        rows.append(row)
r={x["case"]:x for x in rows}
assert r["normal"]["status"]=="completed" and r["normal"]["cost_usd"]>0
assert r["missing_done_and_usage"]["status"]=="completed"
assert r["done_without_finish"]["status"]=="completed"
assert r["malformed_json_frame"]["status"]=="completed"
assert r["complete_without_usage"]["cost_known"] is True
assert r["complete_without_usage"]["cost_usd"]==0
assert r["truncated_without_finish_or_done"]["exception"]=="StreamInterrupted"
print(json.dumps({"source":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
    "cases":rows},indent=2))
