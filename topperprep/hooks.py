app_name = "topperprep"
app_title = "Topperprep"
app_publisher = "Aniruddhsinh Dhummad"
app_description = "Topperprep"
app_email = "test@gmail.com"
app_license = "mit"


scheduler_events = {
    "daily": [
        "topperprep.api.account_deletion.delete_inactive_accounts"
    ]
}

fixtures = [
    {
        "dt": "Number Card",
        "filters": [
            ["module", "=", "Topperprep"]
        ]
    },
    {
        "dt": "Dashboard Chart",
        "filters": [
            ["module", "=", "Topperprep"]
        ]
    }
]
# Apps
# ------------------
# on_login = "topperprep.api.auth.check_single_session"
# on_logout = "topperprep.api.auth.clear_user_session"

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "topperprep",
# 		"logo": "/assets/topperprep/logo.png",
# 		"title": "Topperprep",
# 		"route": "/topperprep",
# 		"has_permission": "topperprep.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/topperprep/css/topperprep.css"
# app_include_js = "/assets/topperprep/js/topperprep.js"

# include js, css files in header of web template
# web_include_css = "/assets/topperprep/css/topperprep.css"
# web_include_js = "/assets/topperprep/js/topperprep.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "topperprep/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "topperprep/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "topperprep.utils.jinja_methods",
# 	"filters": "topperprep.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "topperprep.install.before_install"
# after_install = "topperprep.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "topperprep.uninstall.before_uninstall"
# after_uninstall = "topperprep.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "topperprep.utils.before_app_install"
# after_app_install = "topperprep.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "topperprep.utils.before_app_uninstall"
# after_app_uninstall = "topperprep.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "topperprep.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"topperprep.tasks.all"
# 	],
# 	"daily": [
# 		"topperprep.tasks.daily"
# 	],
# 	"hourly": [
# 		"topperprep.tasks.hourly"
# 	],
# 	"weekly": [
# 		"topperprep.tasks.weekly"
# 	],
# 	"monthly": [
# 		"topperprep.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "topperprep.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "topperprep.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "topperprep.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["topperprep.utils.before_request"]
# after_request = ["topperprep.utils.after_request"]

# Job Events
# ----------
# before_job = ["topperprep.utils.before_job"]
# after_job = ["topperprep.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"topperprep.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

