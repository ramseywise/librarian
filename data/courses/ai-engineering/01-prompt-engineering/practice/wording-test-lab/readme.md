# Wording test lab

One prompt, three wordings of one instruction (prohibition, recipe, recipe with reason) and a no-guidance control, 5 runs each, a table of runs with a match and of the spread. Used by note 04 ("Test the wording against a control").

The harness takes `call_model(system, user, run) -> str`. The shipped `stub_model` is deterministic and planted, so `uv run test.py` runs offline; its table checks the harness and measures no model. To get a real table, write a `call_model` for your provider and call `run_lab(call_model)`. That is a paid run, so decide on it first.

```bash
cd practice/wording-test-lab
uv run wording_test.py   # prints the stub table
uv run test.py           # offline tests
```
