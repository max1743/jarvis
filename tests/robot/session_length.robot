*** Settings ***
Documentation     Lecture 5 change F-01 (finding from the Lecture 4 boundary analysis, BX-01 / TC-06).
...               Criterion: a session length below the minimum is stored as the minimum of 15 minutes,
...               as the input field under Einstellungen states (min="15"). 0 must not become 60.
...               Regression check: an empty field still stores the default of 60 minutes (TC-05).
...               The value is checked after a page reload, so it comes from the browser storage (IndexedDB).
Library           JarvisLibrary.py
Suite Setup       Start Mock Moodle And Jarvis
Suite Teardown    Stop All

*** Test Cases ***
Session Length 0 Is Stored As 15
    [Tags]    F-01    criterion
    Save Session Length    0
    Stored Session Length Should Be    15

Session Length 14 Is Stored As 15
    [Tags]    F-01    criterion
    Save Session Length    14
    Stored Session Length Should Be    15

Empty Session Length Still Stores The Default 60
    [Tags]    TC-05    regression
    Save Session Length    ${EMPTY}
    Stored Session Length Should Be    60

Valid Session Length 45 Is Kept
    [Tags]    regression
    Save Session Length    45
    Stored Session Length Should Be    45
