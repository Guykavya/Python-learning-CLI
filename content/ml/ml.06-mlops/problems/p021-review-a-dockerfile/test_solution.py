import pytest

from solution import dockerfile_problems

CLEAN = """\
FROM python:3.14-slim
WORKDIR /srv
COPY requirements.txt .
COPY wheels /wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt
COPY service/ /srv/
RUN useradd --create-home app && chown -R app /srv
USER app
ENV MODEL_DIR=/srv/model PRED_LOG=/srv/predictions.jsonl
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s CMD python -c "print(1)"
CMD ["uvicorn", "churn_service:app", "--host", "0.0.0.0", "--port", "8000"]
"""

LATEST = CLEAN.replace("FROM python:3.14-slim", "FROM python:latest")
NO_TAG = CLEAN.replace("FROM python:3.14-slim", "FROM python")

CACHE_BUSTING = """\
FROM python:3.14-slim
WORKDIR /srv
COPY . /srv
RUN pip install --no-cache-dir -r requirements.txt
USER app
CMD ["python", "serve.py"]
"""

ROOT_AND_CACHE = """\
FROM python:3.14-slim
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY service/ /srv/
CMD ["python", "serve.py"]
"""

OUTSIDE = """\
FROM python:3.14-slim
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY /home/me/models/model.joblib /srv/model/
COPY ../shared/meta.json /srv/model/
USER app
"""

EVERYTHING = """\
FROM python
COPY . /srv
COPY /models/m.joblib /srv/
RUN pip3 install -r requirements.txt
"""


@pytest.mark.parametrize("name,text,expected", [
    ("clean", CLEAN, []),
    ("latest tag", LATEST, ["base-not-pinned"]),
    ("no tag", NO_TAG, ["base-not-pinned"]),
    ("code copied before the dependencies", CACHE_BUSTING, ["code-before-requirements"]),
    ("root and pip cache", ROOT_AND_CACHE, ["pip-cache", "runs-as-root"]),
    ("model outside the context", OUTSIDE, ["model-outside-context"]),
    ("everything wrong", EVERYTHING, ["base-not-pinned", "code-before-requirements", "model-outside-context", "pip-cache", "runs-as-root"]),
])
def test_six_dockerfiles(name, text, expected):
    assert dockerfile_problems(text) == expected, f"{name}: expected {expected}, got {dockerfile_problems(text)}. Return the sorted list of rule ids, each once."


def test_the_example_of_the_statement():
    assert dockerfile_problems("FROM python:latest\nCOPY . /srv\nRUN pip install -r requirements.txt\n") == \
        ["base-not-pinned", "code-before-requirements", "pip-cache", "runs-as-root"], "The statement example must return the four rule ids sorted: base-not-pinned, code-before-requirements, pip-cache, runs-as-root."


def test_instruction_names_are_case_insensitive_and_comments_are_ignored():
    text = "from python:3.14-slim\n# COPY . /srv\n\nrun pip install --no-cache-dir -r requirements.txt\ncopy service/ /srv/\nuser app\n"
    assert dockerfile_problems(text) == [], "'from', 'run', 'copy' and 'user' in lower case are the same instructions; a commented line is not an instruction."


def test_continued_lines_are_one_instruction():
    text = "FROM python:3.14-slim\nRUN pip install \\\n    --no-cache-dir \\\n    -r requirements.txt\nUSER app\n"
    assert dockerfile_problems(text) == [], "A RUN that continues over three lines with `\\` contains --no-cache-dir: join the lines before you look for it."
    text = "FROM python:3.14-slim\nRUN pip install \\\n    -r requirements.txt\nUSER app\n"
    assert dockerfile_problems(text) == ["pip-cache"], "The continued RUN has no --no-cache-dir."


def test_flags_are_not_arguments():
    text = "FROM python:3.14-slim\nCOPY --chown=app:app requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY --chown=app:app . /srv\nUSER app\n"
    assert dockerfile_problems(text) == [], "`--chown=...` is a flag: the sources of the second COPY are '.', which comes AFTER the pip install, so it is fine."
    text = "FROM python:3.14-slim\nCOPY --chown=app:app . /srv\nRUN pip install --no-cache-dir -r requirements.txt\nUSER app\n"
    assert dockerfile_problems(text) == ["code-before-requirements"], "COPY --chown=app:app . /srv before pip install is still the whole project copied first."


def test_the_last_user_decides():
    base = "FROM python:3.14-slim\nUSER app\nRUN echo hi\n"
    assert dockerfile_problems(base) == [], "A Dockerfile with a pinned base and a non-root last USER must have no problems: return an empty list."
    assert dockerfile_problems(base + "USER root\n") == ["runs-as-root"], "The last USER is root: the container runs as root."
    assert dockerfile_problems("FROM python:3.14-slim\nUSER root\nRUN echo hi\nUSER 1000\n") == [], "A USER root at the beginning, followed by a non-root USER, is fine."
    assert dockerfile_problems("FROM python:3.14-slim\nUSER 0\n") == ["runs-as-root"], "USER 0 is root."


def test_multi_stage_builds():
    text = ("FROM python:3.14-slim AS build\nRUN pip install --no-cache-dir wheel\n"
            "FROM build AS runtime\nCOPY --from=build /root/.cache /cache\nUSER app\n")
    assert dockerfile_problems(text) == [], "'FROM build' names an earlier stage, not an image; COPY --from=build is not a file from outside the context."
    text = "FROM python:3.14-slim AS build\nFROM python:latest AS runtime\nUSER app\n"
    assert dockerfile_problems(text) == ["base-not-pinned"], "A second FROM with :latest is also unpinned."


def test_digest_and_scratch_count_as_pinned():
    digest = "FROM python@sha256:" + "a" * 64 + "\nUSER app\n"
    assert dockerfile_problems(digest) == [], "An image with a digest is pinned, even without a tag."
    assert dockerfile_problems("FROM scratch\nUSER app\n") == [], "scratch is not an image to pin."
    assert dockerfile_problems("FROM registry.example.com:5000/team/python:3.14\nUSER app\n") == [], "A registry port is not a tag: the tag here is 3.14."
    assert dockerfile_problems("FROM registry.example.com:5000/team/python\nUSER app\n") == ["base-not-pinned"], "The registry port is not a tag: this image has no tag."
