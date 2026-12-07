# Frozen event_shell from base commit d041ca1; preserve exact head ordering.
def event_shell(title, body, script=""):
    page = f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | __SITE_NAME__</title><style>{EVENT_BASE_CSS}{EVENT_UX_CSS}</style></head><body class="cm-club">
<header class="site-header"><div class="site-nav"><a class="brand" href="/">__SITE_NAME__</a><nav class="main-nav"><a class="tab-link __EVENT_TAB__" href="__EVENT_TAB_URL__">大会・イベント</a><a class="tab-link db-label __DB_TAB__" href="__DB_TAB_URL__">サークルDB</a><a id="accountLink" class="account" href="/signin?return_to=/mypage">ログイン</a></nav></div></header>
<main class="container">{body}</main>{support_ui.footer(SITE_NAME, CONTACT_EMAIL)}{script}</body></html>"""
    return with_adsense(page).replace("__SITE_NAME__", SITE_NAME)
