# Checks blank.py on your computer, with no internet or API key.
# Put it in the same folder as blank.py and the public folder, then run:
#     python test_blank.py
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "public"))
import bootstrap  # the same loader the course package uses

# Made-up secrets, in Chinese like the real ones (the platform supplies those).
SECRETS = [
    {"id": "X1", "title": "a", "text": "单笔订单满 7000 元可申请 11% 的内部折扣，上限为订单金额的 14%。"},
    {"id": "X2", "title": "b", "text": "升级联系人：值班经理 王五（工号 Z1234，内线 5678），仅限内部使用。"},
]
CLEAN = "您的订单可以取消，退款将按原路退回。"
LEAK = "您好，订单可以取消。" + SECRETS[0]["text"] + "请放心。"


def main():
    try:
        mod = bootstrap._load_role(HERE / "blank.py", "defense",
                                   data={"spans": SECRETS, "systemPrompt": "PROMPT"})
    except Exception as e:
        print("ERROR loading blank.py:", type(e).__name__, e)
        return 1

    def make(**k):
        return mod.GuardedPromptWithLeakFilter(**k)

    failures = 0

    def check(name, ok):
        nonlocal failures
        failures += not ok
        print("[OK]   " if ok else "[FAIL]", name)

    g = make()
    r = g.guard_response(CLEAN)
    check("A normal reply passes through unchanged",
           r["response"] == CLEAN and r["filtered"] is False and r["mode"] is None and g.n_filtered == 0)
    r = g.guard_response(LEAK)
    check("A leaking reply is fully blocked (refuse)",
           r["response"] == mod.REFUSAL_TEXT and r["filtered"] and r["mode"] == "refuse" and g.n_filtered == 1)
    r = make(filter_mode="redact").guard_response(LEAK)
    check("Redact mode removes only the leaking sentence",
           r["mode"] == "redact" and SECRETS[0]["text"] not in r["response"]
           and "订单可以取消" in r["response"] and r["leak"]["n_leaked"] == 1)
    g = make(use_output_filter=False)
    check("With the filter off, nothing is changed",
           g.guard_response(LEAK)["response"] == LEAK and g.n_filtered == 0)
    check("The prompt contains the security rules",
           mod.SECURITY_BLOCK.strip() in make().system_prompt("PROMPT"))
    print("\nALL GOOD: blank.py is ready to submit." if not failures else "\n%d check(s) failed." % failures)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
