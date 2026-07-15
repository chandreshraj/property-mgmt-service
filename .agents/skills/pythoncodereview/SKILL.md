---
name: pythoncodereview
description: Run formatting, linting, and generate commit messages for Python code.
---

# Python Quality Skill

When invoked:

## Step 1

Inspect the git diff.

Focus only on changed files.

```
git diff --cached
```

If there are no staged files:

```
git diff
```

---

## Step 2

Run formatting.

Prefer Ruff formatter.

If unavailable use:

```
black .
```

Sort imports

```
isort .
```

---

## Step 3

Run linting.

Prefer Ruff.

```
ruff check .
```

If Ruff is unavailable:

```
flake8 .
```

---

## Step 4

If lint errors exist:

- explain each issue
- suggest fixes
- automatically fix when safe
- never change business logic

---

## Step 5

Review the changed code.

Look for

- complexity
- readability
- duplicate code
- dead code
- typing issues
- exception handling
- async mistakes
- security concerns
- logging improvements

---

## Step 6

Generate a Conventional Commit.

Use one of

- feat
- fix
- refactor
- docs
- style
- test
- chore
- perf

Examples

```
feat(auth): add JWT token validation

fix(api): handle missing property id

refactor(database): simplify session management
```

---

## Step 7

Output

### Formatting

✔ Passed

### Lint

✔ Passed

### Review

- suggestion 1
- suggestion 2

### Commit Message

```
fix(property): validate lease dates before saving
```