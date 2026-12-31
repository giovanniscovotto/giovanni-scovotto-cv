# Giovanni Scovotto - CV Pipeline

[![Build Status](https://github.com/giovanniscovotto/giovanni-scovotto-cv/actions/workflows/main.yml/badge.svg)](https://github.com/giovanniscovotto/giovanni-scovotto-cv/actions/workflows/main.yml)

This is the CI/CD pipeline that builds, checks and publishes my CV. The CV is written in LaTeX, on top of the [Awesome CV](https://github.com/posquit0/Awesome-CV) template.

Instead of manually compiling the document and updating the hosted file every time I fix a typo, I push the change and GitHub Actions does the rest.

## 📥 See what it made

My current CV is always here:
👉 **[giovanniscovotto.it/cv](https://giovanniscovotto.it/cv)**

## 🔒 Why my CV isn't in this repo

It used to be. Then I noticed that my pipeline was also publishing every old version of my CV in the releases, commits and pull requests. So I split it in two:

| Repository | What it holds |
|---|---|
| This one (public) | The workflow, the PDF check, the template and a sample CV of a person who doesn't exist |
| A private one | My real CV and its releases |

The private repository has no pipeline of its own. It calls [the workflow in this one](.github/workflows/main.yml), pinned to a commit SHA:

```yaml
jobs:
  cv:
    uses: giovanniscovotto/giovanni-scovotto-cv/.github/workflows/main.yml@<commit SHA>
    permissions:
      contents: write
    with:
      publish: true
    secrets:
      GDRIVE_CREDENTIALS_DATA: ${{ secrets.GDRIVE_CREDENTIALS_DATA }}
      # ...and the other secrets, passed one by one
```

The commits here go back to February 2026. I filtered them to keep only the pipeline and template files, and shortened the messages that described CV edits.

## ⚙️ How the pipeline works

Here, every push and pull request runs step 1 on the sample CV. When I push my real CV to `main` in the private repository, all four steps run there:

1. **Build:** The workflow compiles the `.tex` file into a PDF using LuaLaTeX. It then checks that the CV is one page and that its text layer is readable by ATS parsers (`check_pdf.py`).
2. **Release:** It creates a GitHub Release with the PDF, tagged with the date and time. This is the only job that can write to the repository.
3. **Cloud Deployment:** A Python script authenticates via a Google Cloud Service Account and updates the PDF on Google Drive. It *updates* the existing file instead of creating a new one, so the link stays the same. My website picks up the new version from there.
4. **Notification:** Finally, it sends a confirmation email to my inbox with the deployment details and quick links.

## 🛠️ Built with
* **LaTeX (LuaLaTeX)** for typesetting.
* **GitHub Actions** for CI/CD automation.
* **Python (google-api-python-client)** for the Drive integration.
