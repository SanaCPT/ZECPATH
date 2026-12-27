STATUS_FLOW = {

    "Applied": [
        "Shortlisted",
        "Rejected"
    ],

    "Shortlisted": [
        "Interview Scheduled",
        "Rejected"
    ],

    "Interview Scheduled": [
        "Selected",
        "Rejected"
    ],

    "Selected": [],

    "Rejected": []

}


def can_change_status(old_status, new_status):

    return new_status in STATUS_FLOW.get(
        old_status,
        []
    )