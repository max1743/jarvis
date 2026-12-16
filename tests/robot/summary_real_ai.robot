*** Settings ***
Documentation     AC-01 and AC-01b with a real language model: every topic matches a slide heading and its PDF page,
...               and each topic shows a summary of 1–3 sentences.
...               Runs with a real language model (Google Gemini). Needs the environment variable GEMINI_API_KEY;
...               without it the test is skipped. Data as in study_plan.robot (synthetic SLC_Lecture2.pdf, mock Moodle).
Library           JarvisLibrary.py    real_ai=True
Suite Setup       Run Keywords    Skip If    not os.environ.get('GEMINI_API_KEY')    GEMINI_API_KEY not set
...               AND    Start Mock Moodle And Jarvis
Suite Teardown    Stop All

*** Variables ***
${KEY}            ${CURDIR}/../fixtures/answer_key.json
${PDF}            ${CURDIR}/../fixtures/SLC_Lecture2.pdf

*** Test Cases ***
Study Plan With A Real Model Meets AC-01 And AC-01b
    [Tags]    AC-01    AC-01b
    Connect To Moodle
    Assign Folder To Exam    Lecture slides    Klausur Software Life Cycle
    Create Study Plan
    ${topics}=    Get Study Plan Topics
    Run Keyword And Continue On Failure    Summaries Should Have One To Three Sentences    ${topics}
    Topics Should Match Answer Key    ${topics}    ${KEY}    ${PDF}
