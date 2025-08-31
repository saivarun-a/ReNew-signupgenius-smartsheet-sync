sg_bearer_token = "your_signupgenius_token_here" # Provided by SignupGenius

sg_signup_title =  "your_signupgenius_title" # Defined inside SignupGenius

ss_bearer_token = "your_smartsheet_token_here" # Provided by Smartsheets

ss_header = {
        "Authorization" : f"Bearer {ss_bearer_token}",
        "Content-Type": "application/json"
    }

ss_main_sheetname = "your_smartsheet_title" # Defined inside Smartsheets

ss_colnames = {
    "email": "email",
    "name": "Name",
    "phonenumber": "Phone",
    "skill": "Skill",
    "volunteerday": "Volunteer Day",
    "slot": "Slot",
    "comments": "Comments",
    "experience_level": "Experience Level",
    "willing2donate": "Willing to Donate",
    "status": "Status"
}
