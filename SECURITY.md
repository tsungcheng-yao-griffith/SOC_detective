# Security

## Public Edition

Public Edition is Demo-only by default. It uses the bundled scenario rubrics and requires no OpenAI credential. The server checks the `ENABLE_LOCAL_AI` flag at AI dispatch. Keep it unset or `false` on public hosts, and leave OpenAI keys out of the deployment. The app has no browser field for API keys.

## Local AI and credentials

Enable AI only on a trusted local installation. Inspect the code and dependencies before supplying a key. Configure `OPENAI_API_KEY` in the local `.env` or process environment. Keep actual keys out of Git, screenshots, messages, logs, and reports. Share `.env.example` as a template.

Bind the local server to loopback with `python -m streamlit run run_app.py --server.address 127.0.0.1`. Keep it off shared networks and public tunnels. The feature flag does not determine who can reach the server.

Submitting a report in AI-Powered Mode sends the report, scenario context and investigation actions to OpenAI. API usage may incur charges. Use fictional exercise data and keep credentials and real incident details out of reports. AI feedback can be inaccurate and is intended for practice. Demo provides reference answers for self-assessment.

The app validates structured AI responses before displaying feedback as plain text. An invalid response leaves the investigation open. Retry is explicit and can incur another charge.

## Report a vulnerability

Send Tony Yao a private message with the affected version, a short description, and enough information to reproduce the issue safely. Remove credentials and sensitive data from any examples or logs. [Contact Tony Yao on LinkedIn](https://www.linkedin.com/in/tony-tsungcheng-yao-65929a107)
