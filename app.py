import streamlit as st

from src.pipeline import analyze_cv_and_jd


st.set_page_config(
    page_title="RoleFit",
    page_icon="💼",
    layout="wide"
)


st.title("🎯 RoleFit")

st.write(
    "Analyze your CV against a job description "
    "to identify your strengths, skill gaps, and "
    "most relevant projects."
)


# --------------------------------
# File Upload
# --------------------------------

col1, col2 = st.columns(2)


with col1:

    cv_file = st.file_uploader(
        "Upload your CV",
        type=["pdf"]
    )


with col2:

    jd_file = st.file_uploader(
        "Upload Job Description",
        type=["pdf"]
    )


# --------------------------------
# Analysis
# --------------------------------

if cv_file and jd_file:

    st.write(f"CV: {cv_file.name}")
    st.write(f"Job Description: {jd_file.name}")

    if st.button("Analyze", type="primary"):

        st.write("Starting analysis...")

        try:

            with st.spinner(
                "Analyzing CV against the job description..."
            ):

                career_analysis = analyze_cv_and_jd(
                    cv_file,
                    jd_file
                )

            st.session_state["career_analysis"] = career_analysis

            st.success("Analysis completed!")

        except Exception as e:

            st.error(
                "An error occurred during analysis."
            )

            st.exception(e)


# --------------------------------
# Display Results
# --------------------------------

if "career_analysis" in st.session_state:

    career_analysis = st.session_state["career_analysis"]


    # --------------------------------
    # Overall Match
    # --------------------------------

    st.header("📊 Overall Match")

    score = career_analysis.overall_match

    col1, col2 = st.columns([1, 3])

    with col1:

        st.metric(
            "CV–Job Match",
            f"{score}%"
        )

    with col2:

        st.progress(score / 100)


    # --------------------------------
    # Overall Match Reasoning
    # --------------------------------

    if career_analysis.overall_reasoning:

        st.write("### Why this score?")

        st.info(
            career_analysis.overall_reasoning
        )


    # --------------------------------
    # Requirement Analysis
    # --------------------------------

    st.header("📋 Requirement Analysis")

    score_map = {
        "Strong": 1.0,
        "Partial": 0.5,
        "Weak": 0.25,
        "Missing": 0.0
    }


    for item in career_analysis.requirement_analysis:

        strength = item.match_strength

        match_score = score_map.get(
            strength,
            0.0
        )


        # Match indicator

        if strength == "Strong":

            icon = "🟢"

        elif strength == "Partial":

            icon = "🟡"

        elif strength == "Weak":

            icon = "🟠"

        else:

            icon = "🔴"


        col1, col2 = st.columns([4, 1])


        with col1:

            st.subheader(
                f"{icon} {item.requirement}"
            )


        with col2:

            st.write(
                f"**{strength}**"
            )


        st.progress(match_score)


        with st.expander("View analysis"):

            # --------------------------------
            # Relevant Evidence
            # --------------------------------

            if item.relevant_evidence:

                st.write(
                    "### Relevant CV Evidence"
                )

                st.info(
                    item.relevant_evidence
                )


            # --------------------------------
            # Reasoning
            # --------------------------------

            st.write("### Why?")

            st.write(
                item.reasoning
            )


            # --------------------------------
            # Retrieved Evidence
            # --------------------------------

            if item.evidence:

                st.write(
                    "### Supporting Evidence"
                )

                st.info(
                    item.evidence
                )


            # --------------------------------
            # Skill Gap
            # --------------------------------

            if item.skill_gap:

                st.write("### Gap")

                st.warning(
                    item.skill_gap
                )


        st.divider()


    # --------------------------------
    # Professional Experience
    # --------------------------------

    st.header("💼 Professional Experience")


    if career_analysis.experience:

        for experience in career_analysis.experience:

            with st.expander(
                f"{experience.company} — "
                f"{experience.role}"
            ):

                st.write(
                    f"**Experience Type:** "
                    f"{experience.type}"
                )


                st.write("### Description")

                st.write(
                    experience.description
                )


                if experience.technologies:

                    st.write(
                        "### Technologies / Methods"
                    )

                    st.write(
                        " • ".join(
                            experience.technologies
                        )
                    )


    else:

        st.info(
            "No professional experience was identified "
            "in the CV."
        )


    # --------------------------------
    # Recommended Projects
    # --------------------------------

    st.header("🎯 Recommended Projects")


    for i, project in enumerate(
        career_analysis.recommended_projects,
        start=1
    ):

        with st.expander(
            f"{i}. {project.project} — "
            f"{project.match_strength}"
        ):

            st.write(
                "**Why this project?**"
            )

            st.write(
                project.reasoning
            )


    # --------------------------------
    # Skill Gaps
    # --------------------------------

    st.header("⚠️ Skill Gaps")


    if career_analysis.skill_gaps:

        for gap in career_analysis.skill_gaps:

            with st.expander(
                gap.skill
            ):

                st.write(
                    gap.reasoning
                )

    else:

        st.success(
            "No major skill gaps identified."
        )