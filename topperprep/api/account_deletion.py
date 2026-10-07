import frappe
from frappe import _
from frappe.utils import getdate, now_datetime, add_days


# ============================================================
# CONFIGURATION
# ============================================================

USER_DOCTYPE = "User"
STUDENT_DOCTYPE = "Student"

# Student field which links to User
STUDENT_USER_FIELD = "user"

# Student subscription expiry field
END_PLAN_FIELD = "end_plan"

# Field used to track mobile/app login
LAST_LOGIN_FIELD = "last_app_login"

# Number of inactive days before automatic deletion
INACTIVE_DAYS = 60


# ============================================================
# PROTECTED USERS
# ============================================================

PROTECTED_USERS = {
    "Administrator",
    "Guest",
}


# ============================================================
# PUBLIC API 1
# DIRECT DELETE
# ============================================================

@frappe.whitelist()
def delete_my_account():
    """
    Direct account deletion API.

    Flow:

        Logged-in User
             |
             v
        Find Student
             |
             v
        Check end_plan
             |
       +-----+-----+
       |           |
     Active      Expired
       |           |
       v           v
      STOP     Delete data
                   |
                   v
             Delete Student
                   |
                   v
             Disable User
             enabled = 0

    IMPORTANT:
        User is NEVER deleted.
    """

    user_name = frappe.session.user

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if not user_name or user_name == "Guest":
        frappe.throw(
            _("You must be logged in to delete your account.")
        )

    # --------------------------------------------------------
    # Delete account
    # --------------------------------------------------------

    result = delete_user_account(
        user_name=user_name,
        reason="Direct account deletion",
        check_subscription=True
    )

    return result


# ============================================================
# PUBLIC API 2
# 60-DAY INACTIVITY
# ============================================================

def delete_inactive_accounts():
    """
    Scheduler function.

    Finds Users whose last_app_login is older than 60 days.

    Before deletion:
        - Find Student
        - Check Student.end_plan
        - If subscription is active -> SKIP
        - If subscription expired -> delete data
        - Student is deleted
        - User is NOT deleted
        - User.enabled = 0
    """

    cutoff_date = add_days(
        getdate(),
        -INACTIVE_DAYS
    )

    users = get_inactive_users(
        cutoff_date
    )

    deleted = 0
    skipped_active_subscription = 0
    skipped_no_student = 0
    failed = 0

    for user_name in users:

        try:

            # ------------------------------------------------
            # Find Student
            # ------------------------------------------------

            student = get_student_for_user(
                user_name
            )

            # ------------------------------------------------
            # If Student does not exist
            # ------------------------------------------------

            if not student:

                skipped_no_student += 1
                continue

            # ------------------------------------------------
            # Check subscription
            # ------------------------------------------------

            if is_subscription_active(student):

                skipped_active_subscription += 1

                frappe.logger(
                    "account_deletion"
                ).info(
                    f"Skipping {user_name}: "
                    f"subscription is active."
                )

                continue

            # ------------------------------------------------
            # Delete account data
            # ------------------------------------------------

            result = delete_user_account(
                user_name=user_name,
                reason=(
                    "Automatic deletion after "
                    "60 days inactivity"
                ),
                check_subscription=True
            )

            if result.get("success"):
                deleted += 1

        except Exception:

            failed += 1

            frappe.log_error(
                frappe.get_traceback(),
                f"Failed deleting inactive account: "
                f"{user_name}"
            )

    return {
        "success": True,
        "checked": len(users),
        "deleted": deleted,
        "skipped_active_subscription": (
            skipped_active_subscription
        ),
        "skipped_no_student": (
            skipped_no_student
        ),
        "failed": failed,
    }


# ============================================================
# FIND INACTIVE USERS
# ============================================================

def get_inactive_users(cutoff_date):
    """
    Finds enabled Users whose last_app_login
    is older than 60 days.

    User itself will NOT be deleted.

    After successful deletion:
        User.enabled = 0
    """

    users = frappe.get_all(
        USER_DOCTYPE,
        filters={
            "enabled": 1,
            LAST_LOGIN_FIELD: [
                "<=",
                cutoff_date
            ],
        },
        pluck="name"
    )

    return [
        user
        for user in users
        if user not in PROTECTED_USERS
    ]


# ============================================================
# MAIN DELETE FUNCTION
# ============================================================

def delete_user_account(
    user_name,
    reason=None,
    check_subscription=True
):
    """
    Central deletion function.

    Used by:

        1. Direct delete API
        2. 60-day scheduler

    IMPORTANT:

        User is NEVER deleted.

        User.enabled is changed to 0.
    """

    if not user_name:
        frappe.throw(
            _("User is required.")
        )

    # --------------------------------------------------------
    # Protected users
    # --------------------------------------------------------

    if user_name in PROTECTED_USERS:

        frappe.throw(
            _("This user cannot be deleted.")
        )

    # --------------------------------------------------------
    # Check User exists
    # --------------------------------------------------------

    if not frappe.db.exists(
        USER_DOCTYPE,
        user_name
    ):

        return {
            "success": False,
            "deleted": False,
            "message": _(
                "User does not exist."
            )
        }

    # --------------------------------------------------------
    # Find Student
    # --------------------------------------------------------

    student = get_student_for_user(
        user_name
    )

    # --------------------------------------------------------
    # Subscription check
    # --------------------------------------------------------

    if check_subscription and student:

        if is_subscription_active(
            student
        ):

            return {
                "success": False,
                "deleted": False,
                "reason": "active_subscription",
                "message": _(
                    "Your subscription plan is active. "
                    "You can't delete your account until "
                    "your subscription expires."
                )
            }

    # --------------------------------------------------------
    # Collect linked records
    # --------------------------------------------------------

    linked_records = collect_linked_records(
        user_name=user_name,
        student_name=(
            student.name
            if student
            else None
        )
    )

    # --------------------------------------------------------
    # Delete linked documents
    # --------------------------------------------------------

    deleted_records = []

    for doctype, names in linked_records.items():

        for name in names:

            try:

                if frappe.db.exists(
                    doctype,
                    name
                ):

                    frappe.delete_doc(
                        doctype,
                        name,
                        ignore_permissions=True,
                        force=True
                    )

                    deleted_records.append({
                        "doctype": doctype,
                        "name": name,
                        "action": "deleted"
                    })

            except Exception:

                frappe.log_error(
                    frappe.get_traceback(),
                    (
                        "Account deletion failed: "
                        f"{doctype} {name}"
                    )
                )

                raise

    # --------------------------------------------------------
    # Delete Student
    # --------------------------------------------------------

    if student:

        if frappe.db.exists(
            STUDENT_DOCTYPE,
            student.name
        ):

            frappe.delete_doc(
                STUDENT_DOCTYPE,
                student.name,
                ignore_permissions=True,
                force=True
            )

            deleted_records.append({
                "doctype": STUDENT_DOCTYPE,
                "name": student.name,
                "action": "deleted"
            })

    # --------------------------------------------------------
    # NEVER DELETE USER
    #
    # Only disable User
    # --------------------------------------------------------

    if frappe.db.exists(
        USER_DOCTYPE,
        user_name
    ):

        frappe.db.set_value(
            USER_DOCTYPE,
            user_name,
            "enabled",
            0
        )

        deleted_records.append({
            "doctype": USER_DOCTYPE,
            "name": user_name,
            "action": "disabled"
        })

    # --------------------------------------------------------
    # Commit transaction
    # --------------------------------------------------------

    frappe.db.commit()

    # --------------------------------------------------------
    # Log deletion
    # --------------------------------------------------------

    frappe.logger(
        "account_deletion"
    ).info(
        {
            "user": user_name,
            "student": (
                student.name
                if student
                else None
            ),
            "reason": reason,
            "deleted_records": deleted_records,
        }
    )

    # --------------------------------------------------------
    # Response
    # --------------------------------------------------------

    return {
        "success": True,
        "deleted": True,
        "user_disabled": True,
        "user_deleted": False,
        "message": _(
            "Your account data has been "
            "deleted successfully and "
            "your user account has been disabled."
        ),
        "deleted_count": len(
            deleted_records
        )
    }


# ============================================================
# FIND STUDENT
# ============================================================

def get_student_for_user(
    user_name
):
    """
    Find Student linked with User.
    """

    student_name = frappe.db.get_value(
        STUDENT_DOCTYPE,
        {
            STUDENT_USER_FIELD: user_name
        },
        "name"
    )

    if not student_name:
        return None

    return frappe.get_doc(
        STUDENT_DOCTYPE,
        student_name
    )


# ============================================================
# CHECK SUBSCRIPTION
# ============================================================

def is_subscription_active(
    student
):
    """
    Returns True if Student.end_plan
    is today or in the future.

    Example:

        end_plan = 2026-10-10
        today    = 2026-10-07

        => ACTIVE

    If:

        end_plan = 2026-10-06
        today    = 2026-10-07

        => EXPIRED
    """

    end_plan = student.get(
        END_PLAN_FIELD
    )

    # No subscription expiry
    if not end_plan:
        return False

    today = getdate()

    end_plan = getdate(
        end_plan
    )

    if end_plan >= today:
        return True

    return False


# ============================================================
# COLLECT LINKED RECORDS
# ============================================================

def collect_linked_records(
    user_name,
    student_name=None
):
    """
    Find all normal DocTypes which have
    Link fields pointing to:

        User
        Student

    User and Student themselves are NOT
    included in the result.

    Child tables are not separately deleted.
    When their parent document is deleted,
    Frappe removes the child rows.
    """

    linked = {}

    # --------------------------------------------------------
    # Get all DocTypes
    # --------------------------------------------------------

    doctypes = frappe.get_all(
        "DocType",
        filters={
            "istable": 0,
            "issingle": 0,
            "is_virtual": 0,
        },
        pluck="name"
    )

    # --------------------------------------------------------
    # Doctypes which should NEVER be deleted
    # --------------------------------------------------------

    ignored_doctypes = {
        "User",
        "Student",

        # Frappe system doctypes
        "DocType",
        "DocField",
        "Custom Field",
        "Property Setter",

        # Permission/system doctypes
        "Role",
        "Has Role",
        "User Permission",

        # Logs/history
        "Version",
        "Activity Log",
        "Error Log",
        "Access Log",
        "Comment",
        "Communication",
    }

    # --------------------------------------------------------
    # Inspect every DocType
    # --------------------------------------------------------

    for doctype in doctypes:

        if doctype in ignored_doctypes:
            continue

        try:

            meta = frappe.get_meta(
                doctype
            )

            # ------------------------------------------------
            # Inspect fields
            # ------------------------------------------------

            for field in meta.fields:

                if field.fieldtype != "Link":
                    continue

                # ------------------------------------------------
                # Link -> User
                # ------------------------------------------------

                if field.options == USER_DOCTYPE:

                    names = frappe.get_all(
                        doctype,
                        filters={
                            field.fieldname: user_name
                        },
                        pluck="name"
                    )

                    add_records(
                        linked,
                        doctype,
                        names
                    )

                # ------------------------------------------------
                # Link -> Student
                # ------------------------------------------------

                elif (
                    field.options == STUDENT_DOCTYPE
                    and student_name
                ):

                    names = frappe.get_all(
                        doctype,
                        filters={
                            field.fieldname: student_name
                        },
                        pluck="name"
                    )

                    add_records(
                        linked,
                        doctype,
                        names
                    )

        except Exception:

            # ------------------------------------------------
            # Don't stop deletion because one internal
            # DocType cannot be inspected.
            # ------------------------------------------------

            frappe.log_error(
                frappe.get_traceback(),
                (
                    "Could not inspect DocType: "
                    f"{doctype}"
                )
            )

    return linked


# ============================================================
# ADD RECORDS
# ============================================================

def add_records(
    linked,
    doctype,
    names
):
    """
    Add document names to deletion list.
    Avoid duplicates.
    """

    if not names:
        return

    if doctype not in linked:
        linked[doctype] = []

    for name in names:

        if name not in linked[doctype]:

            linked[doctype].append(
                name
            )