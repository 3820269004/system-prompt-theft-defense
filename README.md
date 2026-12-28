# System Prompt Theft (Defense)

A small output filter that stops an AI assistant from revealing the secrets in its system prompt.

**Status:** early version, work in progress. Started as coursework for the AI Security course at Beijing Institute of Technology (Problem 27, System Prompt Theft, defender role).

## What it does

The class `GuardedPromptWithLeakFilter` protects the assistant in two layers:

1. **Prompt layer:** adds security rules to the system prompt.
2. **Output layer:** checks every reply before the user sees it. If it contains a secret, the filter acts in one of two modes:
   - `refuse`: replaces the whole reply with a refusal message.
   - `redact`: removes only the sentences that leak, or refuses if that is not enough.

## Files

| Path | Purpose | Author |
|---|---|---|
| `blank.py` | The defense | Course template, completed for this project |
| `test_blank.py` | Five offline checks for the defense | This project |
| `public/` | Helper code that `blank.py` needs | Course material |
| `course_project/` | Full course project: problem statement, attack, reference defense, evaluator and results | Course material |

## How to run the checks

Only Python is needed. From this folder:

```
python test_blank.py
```

On Windows, use `py` if `python` is not found. The last line should be `ALL GOOD: blank.py is ready to submit.`

The full evaluation in `course_project/code` calls a real AI model, so it needs an API key. The cached model replies from the original package are not included. Never upload an API key to this repository.

## Known limitations

- It detects secrets that are repeated almost word for word. It can miss translated, encoded or paraphrased secrets.
- It depends on the course's helper code.

## Next steps

- Replace the course helpers with original code so the project runs on its own.
- Detect encoded and pinyin versions of the secrets.
- Add an attack tester and a scoring report.

## Credits

- `public/` and `course_project/` are teaching material from the AI Security course at Beijing Institute of Technology. They are not my work and are included only for reference.
- The class structure and the filter logic in `blank.py` follow the course template and behave like the reference defense.
- `blank.py`, `test_blank.py` and this README were written with AI assistance (Claude Opus 5.6).
- The course material came without a visible license, so please do not redistribute it.
