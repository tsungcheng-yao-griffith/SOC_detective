import os
import re
from contextlib import nullcontext
from urllib.parse import quote

import streamlit as st

from incident import (
    MAX_AI_REPORT_LENGTH,
    TIME_LIMIT,
    EvaluationError,
    evaluate_local_report,
    investigate,
    load_incidents,
    local_ai_enabled,
)


DEMO_MODE = "Demo Mode"
AI_MODE = "AI-Powered Mode"
REPORT_TEMPLATE = """Key findings:
[Summarise the important evidence you collected.]

Conclusion:
[Explain what you think happened, why, and any remaining uncertainty.]

Recommended response:
[Describe what should happen next, including any further investigation.]"""
REFLECTION_QUESTIONS = (
    "Did I collect sufficient evidence?",
    "Was my conclusion supported by the evidence?",
    "Was my recommended response proportionate to the risk?",
    "Could I have used my investigation budget more effectively?",
)


# Creator details for the final completion screen.
AUTHOR = {
    "name": "Tony Yao",
    "interests": "Cybersecurity · AI · Human–AI Interaction",
    "introduction": (
        "I created this simulator to explore how interactive scenarios and "
        "AI-powered feedback can help cybersecurity professionals develop "
        "their investigative judgement."
    ),
    "feedback_invitation": (
        "I'd love to hear from you. Whether you have feedback, suggestions for "
        "new scenarios, or ideas for collaboration, feel free to get in touch."
    ),
    "email": "[INSERT EMAIL ADDRESS]",
    "email_subject": "SOC Simulator Feedback",
    "linkedin": "https://www.linkedin.com/in/tony-tsungcheng-yao-65929a107",
}


def show_creator():
    st.divider()
    st.subheader("About the creator")
    st.write(f"**{AUTHOR['name']}**")
    st.caption(AUTHOR["interests"])
    st.write(AUTHOR["introduction"])
    st.write(AUTHOR["feedback_invitation"])

    email = AUTHOR["email"].strip()
    if email and not email.startswith("["):
        address = quote(email, safe="@")
        subject = quote(AUTHOR["email_subject"])
        st.markdown(f"[Email me](mailto:{address}?subject={subject})")

    linkedin = AUTHOR["linkedin"].strip()
    if linkedin and not linkedin.startswith("["):
        st.markdown(f"[Connect on LinkedIn]({linkedin})")


def start_scenario(index):
    for question_index in range(len(REFLECTION_QUESTIONS)):
        st.session_state.pop(f"reflection_{question_index}", None)

    st.session_state.update(
        incident_index=index,
        time=0,
        history=[],
        logs=[],
        report=REPORT_TEMPLATE if index == 0 else "",
        submitted_report="",
        evaluation=None,
        evaluation_mode=None,
        ai_error=None,
        ai_pending=False,
        ai_attempt=0,
        retry_draft=None,
        finished=False,
    )


def start_game():
    start_scenario(0)
    st.session_state.game_mode = (
        st.session_state.get("mode_choice", DEMO_MODE) if local_ai_enabled() else DEMO_MODE
    )


def restart_game():
    start_scenario(0)
    st.session_state.game_mode = None


def evaluate_demo(incident):
    rubric = incident.get("key_artifacts_and_answers") or {}
    return {
        "Key artifacts or evidence": rubric.get("key_artifacts"),
        "Expected conclusion": rubric.get("correct_conclusion"),
        "Recommended response": rubric.get("recommended_response"),
        "Common mistakes": incident.get("common_mistakes"),
    }


def finish_evaluation(report, evaluation, feedback_mode):
    st.session_state.update(
        submitted_report=report,
        evaluation=evaluation,
        evaluation_mode=feedback_mode,
        ai_error=None,
        finished=True,
    )
    st.rerun()


def show_completion_heading(incident, mode, title="Investigation complete"):
    st.header(title)
    st.caption(f"{incident.get('title') or 'Scenario'} · {mode}")


def show_investigation_metrics(label, value):
    time_used = st.session_state.time
    budget, actions, result = st.columns(3)
    budget.metric("Budget used", f"{time_used} / {TIME_LIMIT} units", border=True)
    actions.metric("Actions performed", len(st.session_state.history), border=True)
    result.metric(label, value, border=True)
    st.progress(time_used / TIME_LIMIT, text="Investigation budget used")


def show_submitted_investigation():
    st.subheader("Your investigation")
    st.markdown("**Actions performed**")
    if st.session_state.history:
        st.markdown("\n".join(
            f"{index}. {action}" for index, action in enumerate(st.session_state.history, 1)
        ))
    else:
        st.write("No investigation actions performed.")
    st.markdown("**Submitted report**")
    st.text(st.session_state.submitted_report)


def show_reflection(disclaimer):
    st.subheader("Guided self-assessment")
    st.caption(disclaimer)
    for index, question in enumerate(REFLECTION_QUESTIONS):
        st.radio(question, ("Yes", "Partly", "No"), index=None, horizontal=True,
                 key=f"reflection_{index}")


def show_demo_results(incident, references):
    show_completion_heading(incident, DEMO_MODE)
    st.write("Your report was submitted for self-assessment. It has not been graded.")
    show_investigation_metrics("Report status", "Submitted")

    your_work, reference = st.columns(2)
    with your_work.container(border=True):
        show_submitted_investigation()

    with reference.container(border=True):
        st.subheader("Reference answer")
        if not any(references.values()):
            st.write("No reference answer is available for this scenario.")
        for label, value in references.items():
            if not value:
                continue
            if label == "Common mistakes":
                with st.expander(label):
                    st.markdown("\n".join(f"- {item}" for item in value))
            else:
                st.markdown(f"**{label}**")
                if isinstance(value, list):
                    st.markdown("\n".join(f"- {item}" for item in value))
                else:
                    st.write(value)

    show_reflection(
        "Demo Mode provides reference answers for self-assessment. "
        "It does not automatically assess the accuracy or quality of your report."
    )


def show_investigation_logs():
    for action_name, result in st.session_state.logs:
        with st.container():
            st.markdown(f"### 🔍 {action_name}")
            st.write(result)
            st.divider()


def show_ai_results(incident, evaluation):
    st.header("Case completed")
    st.caption(incident.get("title") or "Scenario")
    st.caption(
        f"Budget used {st.session_state.time} / {TIME_LIMIT} units"
        f" · Actions performed {len(st.session_state.history)}"
    )

    st.subheader("Feedback")
    score = evaluation.get("overall_score")
    if score is not None:
        st.metric("**Overall score**", f"{score} / 100")
    st.text(evaluation["summary"])
    if evaluation["strengths"]:
        st.subheader("Strengths")
        for index, strength in enumerate(evaluation["strengths"], 1):
            st.text(f"{index}. {strength}")
    if evaluation["improvements"]:
        st.subheader("Priorities for next time")
        for index, item in enumerate(evaluation["improvements"], 1):
            st.text(f"{index}. {item['issue']} {item['next_step']}")

    st.subheader("Example report")
    st.caption("One reasonable answer")
    st.text(evaluation["example_report"])

    with st.expander("Review details"):
        st.markdown("**Submitted report**")
        st.text(st.session_state.submitted_report)
        st.markdown("**Actions performed and collected evidence**")
        if not st.session_state.logs:
            st.write("No investigation actions performed.")
        show_investigation_logs()


def action_is_disabled(action_name, cost):
    return (
        st.session_state.finished
        or action_name in st.session_state.history
        or st.session_state.time + cost > TIME_LIMIT
    )


def perform_action(incident, action_name):
    cost = incident["actions"][action_name]["cost"]
    if action_is_disabled(action_name, cost):
        return

    result = investigate(incident, action_name)
    st.session_state.time += cost
    st.session_state.history.append(action_name)
    st.session_state.logs.append((action_name, result))


st.title("🛡️ SOC Investigation Simulator")

ai_available = local_ai_enabled()
if st.session_state.get("game_mode") is None:
    if ai_available:
        st.radio("Choose a game mode", (DEMO_MODE, AI_MODE), key="mode_choice")
        st.write("Demo Mode uses scenario reference answers and requires no API key.")
        st.write("AI-Powered Mode sends your report and scenario context to OpenAI for feedback "
                 "and requires a locally configured API key.")
    else:
        st.write("Play the simulator in Demo Mode and compare your report with scenario reference answers.")
        st.subheader("Privacy-first AI integration")
        st.write("To protect your API credentials, AI-powered evaluation is available exclusively "
                 "in the locally hosted edition. This public version does not collect API keys.")
        repository_url = os.getenv("LOCAL_EDITION_GITHUB_URL", "").strip()
        if re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+/?", repository_url):
            st.link_button("Explore the local edition on GitHub", repository_url)
    st.button("Start Game", type="primary", on_click=start_game)
    st.stop()

if "incidents" not in st.session_state:
    st.session_state.incidents = load_incidents()

incidents = st.session_state.incidents
index = st.session_state.incident_index
incident = incidents[index]
last_scenario = index == len(incidents) - 1

mode = st.session_state.game_mode
demo_complete = st.session_state.finished and st.session_state.evaluation_mode == DEMO_MODE

if last_scenario and st.session_state.finished:
    st.success(f"Training complete! You finished all {len(incidents)} scenarios.")

if not st.session_state.finished or demo_complete:
    with (st.expander("Review incident and collected evidence") if st.session_state.finished else nullcontext()):
        st.caption(f"Game mode: {mode}")
        st.caption(f"Scenario {index + 1} of {len(incidents)}")
        if incident.get("title"):
            st.header(incident["title"])

        st.write(
            f"Investigate the alert to determine what happened and recommend a response. "
            f"You have {TIME_LIMIT} investigation units. Each action shows its cost and "
            "can be used once. You can submit your report before spending all your units."
        )

        st.divider()
        st.subheader("🚨 Incident Alert")
        st.write(incident["description"])
        if incident.get("id") == "INC001":
            st.info(
                "**Your task**\n\n"
                "Investigate the alert and decide whether the sign-in activity is suspicious. "
                "Use your limited investigation time to gather evidence, then submit a short "
                "report explaining your assessment, the evidence behind it, and what you "
                "recommend doing next."
            )

        time_used = st.session_state.time
        col1, col2 = st.columns(2)
        col1.metric("Investigation units used", f"{time_used} / {TIME_LIMIT}")
        col2.metric("Investigation units remaining", TIME_LIMIT - time_used)
        st.progress(time_used / TIME_LIMIT)

        st.subheader("🔎 Investigation Actions")
        if st.session_state.finished:
            st.info("Report submitted. Investigation actions are closed.")
        elif all(
            action_is_disabled(action_name, data["cost"])
            for action_name, data in incident["actions"].items()
        ):
            st.info("No investigation actions are available. You can still submit your report.")

        for action_name, data in incident["actions"].items():
            cost = data["cost"]
            label = f"{action_name} ({cost} {'unit' if cost == 1 else 'units'})"
            if action_name in st.session_state.history:
                label += " · Completed"
            st.button(
                label,
                key=f"action_{index}_{action_name}",
                disabled=action_is_disabled(action_name, cost),
                on_click=perform_action,
                args=(incident, action_name),
            )

        st.subheader("📜 Investigation Logs")
        if not st.session_state.logs:
            st.info("No investigation actions have been performed yet.")

        show_investigation_logs()

if not st.session_state.finished:
    st.subheader("📝 Final Report")
    retry_draft = st.session_state.pop("retry_draft", None)
    if retry_draft is not None:
        st.session_state.report = retry_draft
    if mode == AI_MODE and ai_available:
        st.caption(
            "AI evaluation sends your report and scenario context to OpenAI. API usage may incur "
            "charges. Submit only synthetic exercise data. AI feedback may contain inaccuracies "
            "and is for practice, not a validated competency assessment."
        )
    if index == 0:
        st.caption("Replace the bracketed guidance with your findings. A few clear sentences are enough.")
    report = st.text_area(
        "Summarise the relevant evidence, your conclusion, and your recommended response.",
        key="report",
        height=200,
        max_chars=MAX_AI_REPORT_LENGTH if mode == AI_MODE else None,
    )
    if st.session_state.ai_error:
        st.error(st.session_state.ai_error)
    submitted = st.button(
        "Retry AI evaluation" if st.session_state.ai_error else "📤 Submit Report",
        type="primary",
        key=f"submit_{index}_{st.session_state.ai_attempt}",
        disabled=st.session_state.ai_pending,
    )
    use_demo = bool(st.session_state.ai_error) and st.button(
        "Use Demo reference feedback", disabled=st.session_state.ai_pending
    )
    if (submitted or use_demo) and report.strip() in ("", REPORT_TEMPLATE):
        st.warning("Please add your findings before submitting.")
    elif (submitted or use_demo) and not st.session_state.ai_pending:
        if mode == DEMO_MODE or use_demo:
            finish_evaluation(report, evaluate_demo(incident), DEMO_MODE)

        st.session_state.ai_pending = True
        try:
            with st.spinner("🧠 Senior SOC analyst is evaluating your investigation..."):
                evaluation = evaluate_local_report(report, incident, st.session_state.history)
        except EvaluationError as error:
            st.session_state.update(
                ai_error=str(error),
                retry_draft=report,
                ai_attempt=st.session_state.ai_attempt + 1,
            )
            st.rerun()
        finally:
            st.session_state.ai_pending = False
        finish_evaluation(report, evaluation, AI_MODE)

if st.session_state.finished:
    st.divider()
    if demo_complete:
        show_demo_results(incident, st.session_state.evaluation)
    else:
        show_ai_results(incident, st.session_state.evaluation)

    if last_scenario:
        st.button("Restart Game", type="primary", on_click=restart_game)
        show_creator()
    else:
        st.button(
            "➡️ Start Next Scenario",
            type="primary",
            on_click=start_scenario,
            args=(index + 1,),
        )
