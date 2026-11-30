*** Settings ***
Documentation     Functional criterion (revised after peer review):
...               Given the PDFs assigned to an exam, when Jarvis creates the study plan,
...               then every topic matches a slide heading and links to the correct PDF page number.
...               Data: synthetic SLC_Lecture2.pdf in the mock Moodle course "Software Life Cycle",
...               hand-written answer key tests/fixtures/answer_key.json. The AI is a deterministic stub.
Library           JarvisLibrary.py
Suite Setup       Start Mock Moodle And Jarvis
Suite Teardown    Stop All

*** Variables ***
${KEY}            ${CURDIR}/../fixtures/answer_key.json
${PDF}            ${CURDIR}/../fixtures/SLC_Lecture2.pdf

*** Test Cases ***
Study Plan Topics Match Slide Headings And PDF Pages
    [Tags]    AC-functional
    Connect To Moodle
    Assign Folder To Exam    Lecture slides    Klausur Software Life Cycle
    Create Study Plan
    ${topics}=    Get Study Plan Topics
    Topics Should Match Answer Key    ${topics}    ${KEY}    ${PDF}
