# Environment

Fresh machine setup (macOS or Linux, CPU only):

```
brew install uv            # or the official uv release binary
cd environment
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements.lock.txt
.venv/bin/python -m pytest -q ../tests
```

The extension reads the released classifier scores from `private/third_party/SSME/inputs/CivilComments`, fetched with `git clone https://github.com/divyashan/SSME` at commit 6052ecb233998832c24e89df71f8f8a71fd45e4a. That repository has no license, so the scores are not redistributed with this package. `requirements.in` lists the direct pins; `requirements.lock.txt` is the resolved lock with hashes.
