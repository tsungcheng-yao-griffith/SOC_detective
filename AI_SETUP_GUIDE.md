# AI-assisted setup for SOC Investigation Simulator

## 1. Instructions for the AI assistant

- Act as a patient installation guide. Adapt the explanation to the user's experience. Ask which OS and shell they use, whether they have Python and Git, whether they already have the project files, and whether they eventually want Demo or AI-Powered Mode.
- Give one manageable step at a time. Explain what a command does and where to run it. Provide only the commands relevant to the user's shell. Verify the outcome of each important step before continuing.
- Use actual error text to diagnose failures. Ask for a sanitised excerpt and tell the user to remove credentials, private paths, and sensitive content. Confirm what executed and what the user still needs to run.
- Assume you have no terminal, filesystem, browser, or repository access until you verify the available tools and the user's authorisation. With authorised access, help run ordinary installation commands. Otherwise, ask the user to run them and report the outcome.
- Prefer a project virtual environment, user-level installation, and existing tools. Ask for approval before deleting or overwriting files or performing other potentially destructive operations. Leave project source edits for explicitly requested work.
- Get Demo Mode running and verify it before starting optional Local AI configuration. Follow the credential rules in section 14 throughout.

## 2. Project overview

The simulator is a Python and Streamlit training game with three fictional SOC incidents. Players spend a 12-unit action budget, collect evidence, submit investigations, and review reference answers or AI feedback. The app entry point is `run_app.py`, scenario data is in `incidents.json`, and dependencies are declared in `requirements.txt`.

## 3. Public and Local Edition architecture

| Edition | Availability and configuration |
| --- | --- |
| Public Edition | The default, also usable on your own computer. It offers Demo Mode and requires no key. Leave `ENABLE_LOCAL_AI` unset or set it to `false`. |
| Local Edition | Set `ENABLE_LOCAL_AI=true` in the Streamlit process environment. It offers Demo and AI-Powered Mode, with Demo selected by default. The OpenAI credential is resolved only on AI report submission. |

Both editions use the same code. The flag controls feature availability, so keep it disabled on publicly reachable servers. Your preferred assistant guides installation. The simulator's optional evaluator supports OpenAI only and uses `gpt-6.1-terra`.

## 4. Technical prerequisites

- Python **3.12** with `venv` and pip. The release was tested with Python 3.12.14. The manifest pins Streamlit 1.67.0, OpenAI SDK 3.60.0, and python-dotenv 1.2.4. Install from `requirements.txt` and record the resolved versions if troubleshooting. Other Python versions have not been verified here.
- A browser and network access to obtain the repository and install dependencies. Local Demo needs no OpenAI access. Git is needed only for cloning.
- For optional AI, an OpenAI API project with a valid key, model access, and available quota. A ChatGPT account or subscription alone does not configure API billing.

## 5. Environment discovery

Ask which terminal is in use. In Windows PowerShell, try `py -3.12 --version` and `python --version`. In Windows Command Prompt, the same version checks apply. On macOS or Linux, try `python3.12 --version` or `python3 --version`. Use the command that reports 3.12. Check Git with `git --version`. Confirm whether the current folder contains `run_app.py`, `incidents.json`, and `requirements.txt` with `Get-ChildItem -Name` in PowerShell, `dir` in Command Prompt, or `ls` on macOS or Linux. Ask the user to share only the versions and relevant file names.

## 6. Repository download or cloning

If the files are already present, work in that folder. Otherwise, copy the HTTPS URL from the approved release repository and use it in place of the placeholder below.

```text
git clone "YOUR_RELEASE_REPOSITORY_HTTPS_URL" SOC_detective
cd SOC_detective
```

Alternatively, download and extract an authorised repository ZIP and open a terminal in the extracted project folder. If access is restricted, use a GitHub account with permission or obtain an authorised copy from the owner. Handle GitHub sign-in privately outside the assistant conversation.

## 7. Python virtual environment setup

Create `.venv` in the project folder. Use the matching shell. Substitute the Python 3.12 command already verified if the example command differs.

| Shell | Create | Activate |
| --- | --- | --- |
| Windows PowerShell | `py -3.12 -m venv .venv` | `.\.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `py -3.12 -m venv .venv` | `.venv\Scripts\activate.bat` |
| macOS or Linux, Bash or Zsh | `python3.12 -m venv .venv` | `source .venv/bin/activate` |
| macOS or Linux, Fish | `python3.12 -m venv .venv` | `source .venv/bin/activate.fish` |

Run `python --version` and `python -m pip --version`. Confirm Python 3.12 and a pip path inside `.venv`. If activation is blocked, use `.\.venv\Scripts\python.exe` in PowerShell, `.venv\Scripts\python.exe` in Command Prompt, or `./.venv/bin/python` on macOS or Linux in place of `python` throughout.

## 8. Dependency installation

Install the project manifest into the active environment. Then check for incompatible dependencies.

```text
python -m pip install -r requirements.txt
python -m pip check
```

Confirm the install completed successfully and `pip check` reports no broken requirements. Use the same interpreter for every subsequent command.

## 9. Demo Mode configuration

Demo requires neither an API key nor a `.env` file. Ensure the current shell starts the server with AI disabled. Use the line for your shell.

| Shell | Set Demo-only for this shell or invocation |
| --- | --- |
| PowerShell | `$env:ENABLE_LOCAL_AI = "false"` |
| Command Prompt | `set "ENABLE_LOCAL_AI=false"` |
| Bash, Zsh, or Fish | Prefix the launch command with `env ENABLE_LOCAL_AI=false`. |

Launch and verify Demo using sections 11 and 12 before returning to section 10.

## 10. Optional Local AI configuration

After verifying Demo, stop that server with Ctrl+C and obtain the user's agreement to set up optional AI. Inspect the downloaded source and dependencies before supplying credentials. Ask the user to open their OpenAI API project, review billing and model access, and create a key privately. [OpenAI API key dashboard](https://platform.openai.com/api-keys)

If `.env` is absent, the user can copy `.env.example` to `.env` using their file manager or editor. If it exists, edit it in place without replacing other settings. The following is **placeholder file content**. The user should replace the value privately in their editor and close it before sharing any screen captures.

```dotenv
OPENAI_API_KEY=your_api_key_here
```

Set the feature flag in the server's shell. Editing the flag in `.env` alone does not change this application's edition. If an API key already exists in the process environment, it takes precedence over the value in `.env`.

| Shell | Enable AI for this shell or invocation |
| --- | --- |
| PowerShell | `$env:ENABLE_LOCAL_AI = "true"` |
| Command Prompt | `set "ENABLE_LOCAL_AI=true"` |
| Bash, Zsh, or Fish | Prefix the launch command with `env ENABLE_LOCAL_AI=true`. |

Launch on loopback as shown below. Tell the user that AI submission sends their report and scenario context to OpenAI, may incur charges, and should use synthetic exercise data. Obtain explicit approval before initiating or guiding a live AI submission.

## 11. Application launch

From the project root, use the activated virtual environment or its direct interpreter path.

```text
python -m streamlit run run_app.py --server.address 127.0.0.1
```

Apply the edition setting for the same shell from section 9 or 10. For example, on macOS or Linux with Demo only:

```sh
env ENABLE_LOCAL_AI=false python -m streamlit run run_app.py --server.address 127.0.0.1
```

Open the local URL shown in the terminal, usually `http://127.0.0.1:8501`. Keep the terminal running during play. Use Ctrl+C to stop the server before restarting it with different settings.

## 12. Installation verification

1. Confirm the page loads and **Privacy-first AI integration** appears with AI disabled. Click **Start Game**. Demo works without configuring a key.
2. Take an investigation action. Confirm its evidence appears and its cost is deducted once. Submit a non-empty synthetic report and confirm that the app displays the report alongside reference feedback.
3. Complete all three scenarios. Verify that an advance clears the prior report and evidence, the final completion banner appears, and **Restart Game** returns to the entry screen.
4. If the user chose Local AI, restart with `ENABLE_LOCAL_AI=true` and confirm the mode picker offers **AI-Powered Mode** and defaults to Demo. Select AI and check the disclosure above the report field.
5. After informing the user of the possible charges and obtaining explicit approval, submit a short synthetic report once. Verify that the AI results show concise feedback, an example report, and one collapsed Review details section. If the response fails validation, the app retains the draft and offers an explicit retry or Demo feedback. If the user declines or service access is unavailable, record the optional live check as unverified. Demo verification can still be complete.

## 13. Common troubleshooting procedures

| Symptom | What to check |
| --- | --- |
| Python not installed or found | Try the alternative version command in section 5. If needed, obtain Python 3.12 from the official distributor for the OS and reopen the terminal. Confirm the reported version before proceeding. [Python downloads](https://www.python.org/downloads/) |
| Python version differs | Use an installed 3.12 interpreter explicitly and create the project environment with it. If an existing `.venv` uses another version, ask before replacing it. A separate new environment is also an option. |
| Git not found | Use an authorised ZIP if available. Install Git only if the user needs to clone or use version control. |
| Files or requirements missing | Verify the working folder contains `run_app.py` and `requirements.txt`. Enter the extracted repository folder if the archive created a nested directory. |
| Virtual environment fails to activate | Verify the path and choose the command for the current shell. Use the environment interpreter directly if activation is unavailable. If the OS Python package is missing `venv`, use the distribution's documented Python setup. |
| PowerShell blocks activation scripts | Run `.\.venv\Scripts\python.exe` directly or use Command Prompt with its activation script. Leave security policy intact. |
| Dependency installation fails | Confirm the Python version, network access, and that pip belongs to the virtual environment. Use a sanitised error excerpt to resolve the actual failure. Check organisational proxy or certificate settings through the appropriate support channel. |
| Streamlit command not found | Use `python -m streamlit` from the verified environment. If the module is missing, repeat manifest installation with that interpreter. |
| Port already in use | If your earlier server is running, stop it with Ctrl+C in its terminal. Otherwise add `--server.port 8502` to the launch command and use the new loopback URL. |
| Missing `.env` or API key | Demo can run immediately. For Local AI, confirm the file is named exactly `.env` in the project root, with no `.txt` extension. Have the user privately verify that it contains a non-empty `OPENAI_API_KEY` entry and share only a yes/no result. |
| AI-Powered Mode absent | Check that the server process was restarted from the same terminal where the flag was set to `true`. The variable must be set in that process environment. |
| Authentication or permission error | Have the user check privately that the key belongs to the intended active API project, that a stale environment key is not taking precedence, and that the project is permitted to use the model. Never ask for a key prefix, key value, or credential screenshot. |
| Quota or rate limit error | Ask the user to check the API project's billing, quota, and limits privately. Use Demo feedback or retry explicitly after the issue is resolved. |
| Provider connection, model, or time-out error | Check ordinary connectivity and approved proxy settings, then verify the configured project's model access. Use Demo feedback if service remains unavailable. Keep TLS and firewall protections in place. |

## 14. Security and privacy requirements

- Never ask the user to paste an actual API key into a conversation. Never read, display, transmit, reproduce, or include real credentials in examples, commands, URLs, screenshots, or troubleshooting output. Let the user edit the local credential privately. When checking configuration, use file-existence checks or ask the user to confirm credential presence without sharing its value.
- Keep credential files local and out of Git. If this is a checkout, `git check-ignore .env` can verify the ignore rule without reading the file. Keep `.env.example` limited to placeholders.
- Bind Streamlit to `127.0.0.1` for local execution. Keep Local Edition off shared networks and public tunnels. Keep public deployments Demo-only with no OpenAI credentials.
- Explain the data transfer and possible API charges before AI verification. Use synthetic exercise reports and get the user's approval before initiating a live evaluation. Withhold live evaluation if that approval is missing.

## 15. Completion checklist

- [ ] OS, shell, Python 3.12, and project directory confirmed.
- [ ] Project obtained and dependencies installed in a verified virtual environment.
- [ ] Demo launched and verified without using credentials.
- [ ] Evidence, report feedback, scenario advance, final completion, and restart checked.
- [ ] If requested, Local Edition enabled explicitly with a privately configured key.
- [ ] If approved, one synthetic AI report verified. Otherwise record the optional live check as pending.
- [ ] User knows the launch and stop commands and how to return to Demo-only.

The project uses the [MIT License](LICENSE). See [SECURITY.md](SECURITY.md) for vulnerability reporting.
