# SOC Investigation Simulator

Investigate three simulated SOC incidents, write a report, and compare it with the scenario reference answers.

## Play Online

[Play the SOC Investigation Simulator](https://soc-detective-app.streamlit.app/) and see how you would investigate a simulated incident.

The online Demo runs in your browser with no installation or API key required. For optional AI-powered evaluation, follow the [Local Edition setup guide](AI_SETUP_GUIDE.md).

## Set Up with Your Favourite AI Assistant

Attach [AI_SETUP_GUIDE.md](AI_SETUP_GUIDE.md) to your preferred AI assistant for interactive installation and troubleshooting. The guide first gets Demo Mode running, then walks through optional Local AI setup. Enter any API key privately on your computer.

> I would like to install and run the SOC Investigation Simulator on my computer. Please follow the attached AI_SETUP_GUIDE.md and guide me through the process step by step.

## Run the Demo

Use Python 3.12 (tested with **3.12.14**). From the project folder, activate a virtual environment, install the pinned direct dependencies, and bind Streamlit to localhost. The [AI setup guide](AI_SETUP_GUIDE.md#7-python-virtual-environment-setup) has activation commands for Windows, macOS, and Linux.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run run_app.py --server.address 127.0.0.1
```

Click **Start Game**. Demo Mode requires no credentials.

## Enable AI evaluation locally

1. Inspect the downloaded source and dependencies before supplying credentials. Create an API key in your [OpenAI API project](https://platform.openai.com/api-keys) and verify the project's billing and permissions.
2. If you do not have a local `.env`, copy `.env.example` to `.env`. Set `OPENAI_API_KEY` in that file, or supply it through your local process environment. Keep the file private and out of version control.
3. Set `ENABLE_LOCAL_AI=true` in the server's environment before launching Streamlit. The app reads the feature flag from the process environment so that it can leave `.env` unopened in Demo Mode. The flag in the sample file documents the default and must be exported by your shell or launcher to change it.

```powershell
$env:ENABLE_LOCAL_AI = "true"
python -m streamlit run run_app.py --server.address 127.0.0.1
```

For a POSIX shell, use `ENABLE_LOCAL_AI=true python -m streamlit run run_app.py --server.address 127.0.0.1`.

Choose **AI-Powered Mode** before starting. On submission, the report and scenario context are sent to OpenAI and may incur charges. Use only synthetic exercise data. Feedback can be inaccurate and is for practice. On failure, you can retry or use Demo reference feedback for that scenario.

AI results show an overall score out of 100, a short feedback summary, specific strengths and next steps where relevant, and an example report. Expand Review details to see your submission and collected evidence. Invalid provider responses preserve your draft and investigation so you can retry or choose Demo feedback.

## Keep hosted deployments Demo-only

The flag controls feature availability. It does not detect where the server is running. Treat a publicly reachable server as Public Edition. Leave `ENABLE_LOCAL_AI` unset or set it to `false` in the hosting environment and keep `OPENAI_API_KEY` and local credential files out of the deployment. When offering the local source, optionally set `LOCAL_EDITION_GITHUB_URL` to the HTTPS URL of a GitHub repository viewers can access.

Before sharing a hosted URL, verify that the entry page shows **Privacy-first AI integration**, offers no AI mode or key field, and completes all three scenarios in Demo. A localhost binding is for execution on your device and should not be exposed via a proxy or tunnel when AI is enabled.

For credential handling and vulnerability reporting, see [SECURITY.md](SECURITY.md).

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Creator

Created by Tony Yao. [Connect with Tony Yao on LinkedIn](https://www.linkedin.com/in/tony-tsungcheng-yao-65929a107).

## License

Released under the [MIT License](LICENSE).
