"""Sanad bilingual support workspace. Built against the repository's current FastAPI contracts."""
from __future__ import annotations

from pathlib import Path
from datetime import datetime
from html import escape
import streamlit as st

from config import APP_TITLE, APP_SUBTITLE, MAX_TICKETS_PER_REQUEST
from services.api_client import APIClient, APIError
from i18n import t
from styles import apply_styles

st.set_page_config(page_title=APP_TITLE, page_icon="✦", layout="wide", initial_sidebar_state="expanded")

# ---------- Session and shared helpers ----------
def init_state():
    defaults = {
        "lang": "en", "page": "overview", "access_token": None, "current_user": None,
        "selected_ticket_id": None, "ticket_search": "", "tickets_page": 0, "tickets_filter_signature": None, "active_workflows": {}, "agent_edit_mode": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def tr(key: str) -> str:
    return t(key, st.session_state.lang)


def api() -> APIClient:
    return APIClient(st.session_state.get("access_token"))


def notify_error(exc: Exception):
    st.error(f"{tr('error')}: {exc}")
    if isinstance(exc, APIError) and exc.status_code == 401:
        st.session_state.access_token = None
        st.session_state.current_user = None
        st.rerun()


def set_page(page: str):
    st.session_state.page = page


def set_language():
    st.session_state.lang = "ar" if st.session_state.lang == "en" else "en"


def status_label(value: str) -> str:
    return tr(value) if value in {"new", "in_progress", "pending", "resolved", "closed"} else value.replace("_", " ").title()


def channel_label(value: str) -> str:
    key = {"email": "channel_email", "website": "website", "mobile_app": "mobile_app", "live_chat": "live_chat", "phone": "phone"}.get(value)
    return tr(key) if key else value.replace("_", " ").title()


def category_label(value: str | None) -> str:
    return tr(f"cat_{value}") if value and f"cat_{value}" in __import__("i18n").STRINGS[st.session_state.lang] else (value or "—")


def priority_label(value: str | None) -> str:
    return tr(f"priority_{value}") if value and f"priority_{value}" in __import__("i18n").STRINGS[st.session_state.lang] else (value or "—")


def role_label(value: str) -> str:
    return tr("admin") if value == "admin" else tr("support_agent")


def hero(kicker: str, title: str, subtitle: str):
    st.markdown(f"<div class='hero'><div class='hero-kicker'>{escape(str(kicker))}</div><div class='hero-title'>{escape(str(title))}</div><div class='hero-sub'>{escape(str(subtitle))}</div></div>", unsafe_allow_html=True)


def brand():
    st.markdown("<div class='sanad-brand'><div class='sanad-logo'>✦</div><div><div class='sanad-brand-name'>Sanad</div><div class='sanad-brand-sub'>SERVICE DESK INTELLIGENCE</div></div></div>", unsafe_allow_html=True)


def fetch_tickets(search: str | None = None, status: str | None = None, channel: str | None = None, skip: int = 0, limit: int = MAX_TICKETS_PER_REQUEST):
    params = {"skip": skip, "limit": limit}
    if search and search.strip(): params["search"] = search.strip()
    if status: params["status"] = status
    if channel: params["channel"] = channel
    return api().get("/api/v1/tickets/", params=params) or []


def fetch_ticket(ticket_id: int):
    return api().get(f"/api/v1/tickets/{ticket_id}")


def ticket_card(ticket: dict, key_prefix: str = "ticket"):
    tid = ticket.get("id")
    subject = ticket.get("subject", "Untitled ticket")
    st.markdown(f"**#{tid} · {subject}**  \n<span class='pill'>{status_label(ticket.get('status','new'))}</span>", unsafe_allow_html=True)
    if st.button(f"{tr('open')}  →", key=f"{key_prefix}_open_{tid}", use_container_width=True):
        st.session_state.selected_ticket_id = tid
        st.session_state.page = "tickets"
        st.rerun()


def render_language_button(location: str = "lang"):
    label = tr("switch_language")
    if st.button(f"文  {label}", key=f"language_{location}", use_container_width=True):
        set_language()
        st.rerun()

# ---------- Authentication ----------
def render_login():
    apply_styles(st.session_state.lang)
    left, center, right = st.columns([1, 1.1, 1])
    with right:
        render_language_button("login")
    with center:
        brand()
        st.markdown(f"<div class='login-shell'><div class='section-kicker'>{tr('kicker_welcome')}</div><h1>{tr('sign_in')}</h1><p class='muted'>{tr('sign_in_hint')}</p></div>", unsafe_allow_html=True)
        with st.form("login_form", border=False):
            email = st.text_input(tr("email"), placeholder="name@kemetmarket.com")
            password = st.text_input(tr("password"), type="password")
            submitted = st.form_submit_button(tr("login"), use_container_width=True)
        if submitted:
            if not email.strip() or not password:
                st.warning(f"{tr('email')} / {tr('password')}")
            else:
                try:
                    result = APIClient().post("/api/v1/auth/login", json={"email": email.strip(), "password": password})
                    st.session_state.access_token = result["access_token"]
                    st.session_state.current_user = None
                    st.rerun()
                except Exception as exc:
                    notify_error(exc)
        st.caption(tr("app_tagline"))


def load_current_user():
    if st.session_state.current_user:
        return st.session_state.current_user
    try:
        user = api().get("/api/v1/auth/me")
        st.session_state.current_user = user
        return user
    except Exception as exc:
        notify_error(exc)
        return None


def perform_logout():
    try:
        api().post("/api/v1/auth/logout")
    except Exception:
        # Clear local session even if the API is temporarily unavailable.
        pass
    for key in ["access_token", "current_user", "selected_ticket_id", "active_workflows", "agent_edit_mode"]:
        st.session_state[key] = None if key in {"access_token", "current_user", "selected_ticket_id"} else {}
    st.session_state.page = "overview"
    st.rerun()

# ---------- Sidebar ----------
def render_sidebar(user: dict):
    with st.sidebar:
        brand()
        st.markdown(f"<div class='muted'>{escape(str(user.get('full_name','')))}</div><div class='pill'>{escape(role_label(user.get('role','support_agent')))}</div>", unsafe_allow_html=True)
        st.divider()
        render_language_button("sidebar")
        try:
            api().get("/health")
            st.markdown(f"<div class='muted'><span class='status-dot'></span>{tr('api_online')}</div>", unsafe_allow_html=True)
        except Exception:
            st.markdown(f"<div class='muted'>● {tr('api_offline')}</div>", unsafe_allow_html=True)
        st.divider()
        st.caption(tr("navigation"))
        nav = [
            ("overview", "◫", "overview"), ("tickets", "▤", "tickets"), ("new_ticket", "+", "new_ticket"),
            ("ai_studio", "✧", "ai_studio"), ("knowledge", "⌘", "knowledge"),
        ]
        if user.get("role") == "admin":
            nav.append(("team", "♙", "team"))
        nav.append(("profile", "◎", "profile"))
        for page, glyph, label in nav:
            if st.button(f"{glyph}   {tr(label)}", key=f"nav_{page}", use_container_width=True, type="primary" if st.session_state.page == page else "secondary"):
                set_page(page)
                st.rerun()
        st.divider()
        if st.button(f"↪  {tr('logout')}", key="logout_button", use_container_width=True, type="secondary"):
            perform_logout()

# ---------- Overview ----------
def render_overview(user: dict):
    hero(tr("kicker_operations"), f"{tr('welcome')}, {user.get('full_name','').split(' ')[0]}", tr("overview_sub"))
    try:
        tickets = fetch_tickets()
    except Exception as exc:
        notify_error(exc)
        return
    counts = {key: sum(1 for item in tickets if item.get("status") == key) for key in ["new", "in_progress", "pending", "resolved", "closed"]}
    cols = st.columns(5)
    metric_items = [("total_tickets", len(tickets)), ("new", counts["new"]), ("in_progress", counts["in_progress"]), ("pending", counts["pending"]), ("resolved", counts["resolved"])]
    for col, (label, value) in zip(cols, metric_items):
        with col: st.metric(tr(label), value)
    st.caption(tr("ticket_count_note"))
    st.markdown(f"<div class='section-kicker'>{tr('kicker_queue')}</div>", unsafe_allow_html=True)
    st.subheader(tr("recent_tickets"))
    if not tickets:
        st.info(tr("no_data"))
    else:
        for item in tickets[:8]:
            with st.container(border=True):
                a, b, c = st.columns([5, 2, 1])
                with a:
                    st.markdown(f"**#{item['id']} · {item['subject']}**")
                    st.caption(item.get("message", ""))
                with b: st.markdown(f"<span class='pill'>{status_label(item.get('status','new'))}</span>", unsafe_allow_html=True)
                with c:
                    if st.button(tr("open"), key=f"overview_open_{item['id']}"):
                        st.session_state.selected_ticket_id = item["id"]
                        set_page("tickets")
                        st.rerun()
    if st.button(tr("view_all"), key="overview_all"):
        set_page("tickets")
        st.rerun()

# ---------- Ticket list and create ----------
def render_ticket_list():
    hero(tr("kicker_operations"), tr("tickets"), tr("overview_sub"))
    f1, f2, f3 = st.columns([3, 1.5, 1.5])
    with f1: search = st.text_input(tr("search"), key="tickets_search_input")
    with f2: status_choice = st.selectbox(tr("status"), [tr("all_statuses"), "new", "in_progress", "pending", "resolved", "closed"], format_func=lambda x: tr("all_statuses") if x == tr("all_statuses") else status_label(x))
    with f3: channel_choice = st.selectbox(tr("channel"), [tr("all_channels"), "email", "website", "mobile_app", "live_chat", "phone"], format_func=lambda x: tr("all_channels") if x == tr("all_channels") else channel_label(x))
    filters = (search.strip(), None if status_choice == tr("all_statuses") else status_choice, None if channel_choice == tr("all_channels") else channel_choice)
    if st.session_state.tickets_filter_signature != filters:
        st.session_state.tickets_page = 0
        st.session_state.tickets_filter_signature = filters
    page_size = 25
    try:
        items = fetch_tickets(filters[0] or None, filters[1], filters[2], skip=st.session_state.tickets_page * page_size, limit=page_size)
    except Exception as exc:
        notify_error(exc)
        return
    st.caption(f"{len(items)} · {tr('total_tickets')} · {st.session_state.tickets_page + 1}")
    if not items:
        st.info(tr("no_tickets"))
        return
    for item in items:
        with st.container(border=True):
            c1, c2, c3 = st.columns([5, 2, 1.2])
            with c1:
                st.markdown(f"**#{item['id']} · {item['subject']}**")
                st.caption(item.get("message", ""))
            with c2:
                st.markdown(f"<span class='pill'>{status_label(item.get('status','new'))}</span>", unsafe_allow_html=True)
            with c3:
                if st.button(tr("open"), key=f"ticket_open_{item['id']}", use_container_width=True):
                    st.session_state.selected_ticket_id = item["id"]
                    st.rerun()
    prev_col, next_col, _ = st.columns([1, 1, 4])
    with prev_col:
        if st.button(tr("previous"), key="tickets_previous", disabled=st.session_state.tickets_page == 0, use_container_width=True):
            st.session_state.tickets_page -= 1
            st.rerun()
    with next_col:
        if st.button(tr("next"), key="tickets_next", disabled=len(items) < page_size, use_container_width=True):
            st.session_state.tickets_page += 1
            st.rerun()


def render_create_ticket():
    hero(tr("kicker_new_request"), tr("create_ticket_title"), tr("create_ticket_hint"))
    with st.form("create_ticket_form"):
        subject = st.text_input(tr("subject"), placeholder=tr("subject_placeholder"))
        customer_email = st.text_input(tr("customer_email"), placeholder="customer@example.com")
        channel = st.selectbox(tr("channel"), ["email", "website", "mobile_app", "live_chat", "phone"], format_func=channel_label)
        description = st.text_area(tr("description"), height=180, placeholder=tr("description_placeholder"))
        st.caption(tr("privacy_note"))
        submit = st.form_submit_button(tr("create"), use_container_width=True)
    if submit:
        payload = {"subject": subject.strip(), "description": description.strip(), "customer_email": customer_email.strip() or None, "channel": channel}
        try:
            result = api().post("/api/v1/tickets/", json=payload)
            st.success(f"{tr('ticket_created')} · #{result.get('id')}")
            st.session_state.selected_ticket_id = result.get("id")
            st.session_state.page = "tickets"
            st.rerun()
        except Exception as exc:
            notify_error(exc)

# ---------- Ticket details ----------
def render_ticket_metadata(ticket: dict):
    items = [
        ("status", status_label(ticket.get("status", "new"))), ("channel", channel_label(ticket.get("channel", ""))),
        ("category", category_label(ticket.get("category"))), ("priority", priority_label(ticket.get("priority"))),
        ("department", tr(f"dept_{ticket.get('department')}") if ticket.get("department") else "—"), ("language_label", tr("lang_ar") if ticket.get("language") == "ar" else tr("lang_en") if ticket.get("language") == "en" else "—"),
        ("confidence", f"{ticket.get('confidence'):.0%}" if isinstance(ticket.get("confidence"), (float, int)) else "—"),
    ]
    cols = st.columns(4)
    for index, (label, value) in enumerate(items):
        with cols[index % 4]:
            st.markdown(f"<div class='muted'>{tr(label)}</div><div style='font-size:16px;font-weight:700;margin:3px 0 14px'>{value}</div>", unsafe_allow_html=True)


def render_ticket_messages(ticket_id: int):
    st.subheader(tr("conversation"))
    try:
        messages = api().get(f"/api/v1/tickets/{ticket_id}/messages") or []
    except APIError as exc:
        if exc.status_code == 404:
            messages = []
        else:
            notify_error(exc); return
    if not messages:
        st.caption(tr("no_messages"))
    for message in messages:
        internal = message.get("is_internal", False)
        sender_type = message.get("sender_type", "system")
        sender = tr(f"sender_{sender_type}") if f"sender_{sender_type}" in __import__("i18n").STRINGS[st.session_state.lang] else sender_type.replace("_", " ").title()
        stamp = message.get("created_at", "")
        with st.container(border=True):
            c1, c2 = st.columns([5, 1.5])
            with c1: st.markdown(f"**{sender}** · {stamp}")
            with c2: st.markdown(f"<span class='pill {'pill-amber' if internal else 'pill-green'}'>{tr('internal') if internal else tr('customer_visible')}</span>", unsafe_allow_html=True)
            st.write(message.get("content", ""))
    with st.form(f"internal_note_form_{ticket_id}"):
        note = st.text_area(tr("internal_note"), placeholder=tr("message_content"), height=100)
        submit = st.form_submit_button(tr("add_note"))
    if submit:
        if not note.strip():
            st.warning(tr("message_content"))
        else:
            try:
                api().post(f"/api/v1/tickets/{ticket_id}/messages", json={"content": note.strip()})
                st.success(tr("note_added")); st.rerun()
            except Exception as exc: notify_error(exc)


def render_citations(citations):
    if not citations:
        st.caption(tr("no_citations")); return
    for source in citations:
        name = source.get("source", source.get("document", "Knowledge document"))
        page = source.get("page_number", source.get("page", "—"))
        sid = source.get("source_id")
        st.markdown(f"<div class='source-card'><div class='source-name'>{escape((tr('source') + ' ' + str(sid) + ' · ') if sid else '')}{escape(str(name))}</div><div class='source-page'>{tr('page')} {escape(str(page))}</div></div>", unsafe_allow_html=True)


def submit_agent_decision(ticket_id: int, thread_id: str, decision: str, edited_response: str | None = None, comment: str | None = None):
    payload = {"decision": decision}
    if decision == "edited": payload["edited_response"] = edited_response
    if comment: payload["comment"] = comment
    try:
        result = api().post(f"/api/v1/tickets/agent/{thread_id}/decision", json=payload)
        st.session_state.active_workflows[ticket_id] = {"thread_id": thread_id, "result": result, "status": result.get("status", "completed")}
        st.session_state.agent_edit_mode[ticket_id] = False
        st.success(tr("decision_done")); st.rerun()
    except Exception as exc:
        notify_error(exc)


def render_agent_panel(ticket_id: int):
    st.subheader(tr("ai_agent"))
    st.caption(tr("ai_agent_hint"))
    workflow = st.session_state.active_workflows.get(ticket_id)
    if not workflow:
        st.info(tr("start_agent_help"))
        if st.button(f"✧  {tr('start_agent')}", key=f"start_agent_{ticket_id}", use_container_width=True):
            try:
                with st.spinner(tr("loading")):
                    result = api().post(f"/api/v1/tickets/{ticket_id}/agent")
                st.session_state.active_workflows[ticket_id] = {"thread_id": result["thread_id"], "result": result, "status": result.get("status")}
                st.rerun()
            except Exception as exc: notify_error(exc)
        return
    thread_id = workflow["thread_id"]
    try:
        current_status = api().get(f"/api/v1/tickets/agent/{thread_id}")
        workflow["status"] = current_status.get("status", workflow.get("status"))
    except Exception:
        current_status = workflow.get("result", {})
    result = workflow.get("result", {})
    st.markdown(f"<span class='pill pill-amber'>{tr('waiting') if workflow.get('status') == 'waiting_for_approval' else tr('completed')}</span> <span class='muted'>{tr('workflow_id')}: {thread_id[:8]}…</span>", unsafe_allow_html=True)
    draft = result.get("draft_response")
    if not draft:
        draft = result.get("approval_request", [{}])[0].get("draft_response") if result.get("approval_request") else None
    citations = result.get("citations") or (result.get("approval_request", [{}])[0].get("citations", []) if result.get("approval_request") else [])
    rationale = result.get("rationale") or (result.get("approval_request", [{}])[0].get("rationale") if result.get("approval_request") else None)
    if workflow.get("status") == "waiting_for_approval":
        st.markdown(f"**{tr('draft')}**")
        if draft: st.text_area(tr("draft"), value=draft, height=180, disabled=True, key=f"draft_{ticket_id}_{thread_id}")
        if rationale:
            st.markdown(f"**{tr('rationale')}**")
            st.write(rationale)
        st.markdown(f"**{tr('citations')}**")
        render_citations(citations)
        edit_mode = st.session_state.agent_edit_mode.get(ticket_id, False)
        if edit_mode:
            with st.form(f"edit_agent_form_{ticket_id}_{thread_id}"):
                edited = st.text_area(tr("edited_response"), value=draft or "", height=190)
                comment = st.text_input(tr("review_comment"))
                c1, c2 = st.columns(2)
                with c1: submit_edit = st.form_submit_button(tr("approve"), use_container_width=True)
                with c2: cancel_edit = st.form_submit_button(tr("cancel"), use_container_width=True)
            if submit_edit:
                if not edited.strip(): st.warning(tr("edited_response"))
                else: submit_agent_decision(ticket_id, thread_id, "edited", edited.strip(), comment.strip() or None)
            if cancel_edit:
                st.session_state.agent_edit_mode[ticket_id] = False; st.rerun()
        else:
            comment = st.text_input(tr("review_comment"), key=f"review_comment_{ticket_id}_{thread_id}")
            c1, c2, c3 = st.columns(3)
            with c1:
                if st.button(f"✓  {tr('approve')}", key=f"approve_{ticket_id}_{thread_id}", use_container_width=True):
                    submit_agent_decision(ticket_id, thread_id, "approved", comment=comment.strip() or None)
            with c2:
                if st.button(f"✎  {tr('edit')}", key=f"edit_{ticket_id}_{thread_id}", use_container_width=True):
                    st.session_state.agent_edit_mode[ticket_id] = True; st.rerun()
            with c3:
                if st.button(f"×  {tr('cancel')}", key=f"cancel_{ticket_id}_{thread_id}", type="secondary", use_container_width=True):
                    submit_agent_decision(ticket_id, thread_id, "cancelled", comment=comment.strip() or None)
    else:
        st.success(tr("completed"))
        final_response = current_status.get("final_response") or result.get("final_response")
        if final_response:
            st.markdown(f"**{tr('customer_reply')}**")
            st.write(final_response)
        decision = current_status.get("decision") or result.get("decision")
        if decision: st.caption(f"{tr('status')}: {tr('agent_' + decision) if 'agent_' + decision in __import__('i18n').STRINGS[st.session_state.lang] else decision}")
        if st.button(tr("start_agent"), key=f"new_agent_{ticket_id}"):
            st.session_state.active_workflows.pop(ticket_id, None); st.rerun()


def render_ticket_detail(ticket_id: int):
    try:
        ticket = fetch_ticket(ticket_id)
    except Exception as exc:
        notify_error(exc); return
    top1, top2 = st.columns([4, 1])
    with top1: hero(f"TICKET #{ticket_id}", ticket.get("subject", ""), tr("ticket_details"))
    with top2:
        if st.button(f"← {tr('back_tickets')}", use_container_width=True):
            st.session_state.selected_ticket_id = None; st.rerun()
    st.markdown(f"<div class='section-kicker'>{tr('kicker_classification')}</div>", unsafe_allow_html=True)
    render_ticket_metadata(ticket)
    with st.expander(tr("description"), expanded=True):
        if ticket.get("customer_email"):
            st.caption(f"{tr('customer_email')}: {ticket.get('customer_email')}")
        st.write(ticket.get("description", ""))
    with st.expander(tr("save_changes"), expanded=False):
        with st.form(f"ticket_update_{ticket_id}"):
            subject = st.text_input(tr("subject"), value=ticket.get("subject", ""))
            description = st.text_area(tr("description"), value=ticket.get("description", ""), height=130)
            status_value = st.selectbox(tr("status"), ["new", "in_progress", "pending", "resolved", "closed"], index=["new", "in_progress", "pending", "resolved", "closed"].index(ticket.get("status", "new")))
            submit = st.form_submit_button(tr("save_changes"))
        if submit:
            try:
                api().put(f"/api/v1/tickets/{ticket_id}", json={"subject": subject, "description": description, "status": status_value})
                st.success(tr("ticket_updated")); st.rerun()
            except Exception as exc: notify_error(exc)
    if (st.session_state.current_user or {}).get("role") == "admin":
        with st.expander(tr("delete_ticket"), expanded=False):
            confirm_delete = st.checkbox(tr("confirm_delete_ticket"), key=f"confirm_delete_{ticket_id}")
            if st.button(tr("delete_ticket"), key=f"delete_ticket_{ticket_id}", type="secondary", disabled=not confirm_delete):
                try:
                    api().delete(f"/api/v1/tickets/{ticket_id}")
                    st.session_state.selected_ticket_id = None
                    st.success(tr("ticket_deleted")); st.rerun()
                except Exception as exc: notify_error(exc)
    st.divider()
    left, right = st.columns([1.1, .9], gap="large")
    with left: render_ticket_messages(ticket_id)
    with right: render_agent_panel(ticket_id)

# ---------- AI workspace ----------
def render_ai_studio():
    hero(tr("kicker_ai_human"), tr("ai_studio"), tr("ai_studio_hint"))
    try: tickets = fetch_tickets()
    except Exception as exc: notify_error(exc); return
    if not tickets:
        st.info(tr("no_tickets")); return
    options = {f"#{x['id']} · {x['subject']}": x["id"] for x in tickets}
    selected_label = st.selectbox(tr("choose_ticket"), list(options.keys()))
    selected_id = options[selected_label]
    if st.button(tr("open_ticket"), use_container_width=True):
        st.session_state.selected_ticket_id = selected_id
        st.session_state.page = "tickets"
        st.rerun()
    st.divider()
    render_agent_panel(selected_id)
    st.caption(tr("human_approval_note"))

# ---------- Knowledge base (local read-only reference library) ----------
def render_knowledge_base():
    hero(tr("kicker_kb"), tr("kb_title"), tr("kb_hint"))
    st.markdown(f"<span class='pill'>{tr('read_only')}</span>", unsafe_allow_html=True)
    lang_code = "ar" if st.session_state.lang == "ar" else "en"
    docs_dir = Path(__file__).resolve().parents[1] / "data" / "knowledge_base" / "markdown"
    docs = sorted(docs_dir.glob(f"SL-KB-*_{lang_code}.md")) if docs_dir.exists() else []
    query = st.text_input(tr("kb_search"))
    matches = []
    for path in docs:
        try: content = path.read_text(encoding="utf-8")
        except OSError: continue
        if not query or query.casefold() in path.name.casefold() or query.casefold() in content.casefold():
            matches.append((path, content))
    st.caption(f"{len(matches)} / {len(docs)}")
    if not matches: st.info(tr("kb_no_docs")); return
    for path, content in matches:
        with st.expander(path.stem.replace("_", " · "), expanded=False):
            st.markdown(content)

# ---------- Admin team ----------
def render_team():
    user = st.session_state.current_user or {}
    if user.get("role") != "admin": st.warning(tr("no_access")); return
    hero(tr("kicker_admin"), tr("team_title"), tr("team_hint"))
    with st.expander(f"＋ {tr('add_user')}", expanded=False):
        with st.form("create_team_member"):
            full_name = st.text_input(tr("full_name"))
            email = st.text_input(tr("email"))
            password = st.text_input(tr("temporary_password"), type="password")
            role = st.selectbox(tr("role"), ["support_agent", "admin"], format_func=role_label)
            submit = st.form_submit_button(tr("create_user"), use_container_width=True)
        if submit:
            try:
                api().post("/api/v1/users/", json={"full_name": full_name.strip(), "email": email.strip(), "password": password, "role": role})
                st.success(tr("user_created")); st.rerun()
            except Exception as exc: notify_error(exc)
    st.subheader(tr("users"))
    search = st.text_input(tr("search_team"))
    try: users = api().get("/api/v1/users/", params={"search": search or None, "skip": 0, "limit": 100}) or []
    except Exception as exc: notify_error(exc); return
    if not users: st.info(tr("no_team")); return
    for member in users:
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([3, 2, 1.5, 1.5])
            with c1:
                st.markdown(f"**{member['full_name']}**")
                st.caption(member["email"])
            with c2: st.write(role_label(member["role"]))
            with c3: st.markdown(f"<span class='pill {'pill-green' if member['is_active'] else 'pill-red'}'>{tr('active') if member['is_active'] else tr('inactive')}</span>", unsafe_allow_html=True)
            with c4:
                if st.button(tr("edit_user"), key=f"edit_member_{member['id']}"):
                    st.session_state[f"editing_user_{member['id']}"] = not st.session_state.get(f"editing_user_{member['id']}", False)
            if st.session_state.get(f"editing_user_{member['id']}", False):
                with st.form(f"edit_member_form_{member['id']}"):
                    new_name = st.text_input(tr("full_name"), value=member["full_name"])
                    new_email = st.text_input(tr("email"), value=member["email"])
                    new_role = st.selectbox(tr("role"), ["admin", "support_agent"], index=0 if member["role"] == "admin" else 1, format_func=role_label)
                    save = st.form_submit_button(tr("update_user"))
                if save:
                    try:
                        api().put(f"/api/v1/users/{member['id']}", json={"full_name": new_name, "email": new_email, "role": new_role})
                        st.success(tr("user_updated")); st.rerun()
                    except Exception as exc: notify_error(exc)
            toggle_label = tr("deactivate") if member["is_active"] else tr("activate")
            if st.button(toggle_label, key=f"toggle_member_{member['id']}", type="secondary"):
                try:
                    api().patch(f"/api/v1/users/{member['id']}/status", json={"is_active": not member["is_active"]})
                    st.success(tr("status_updated")); st.rerun()
                except Exception as exc: notify_error(exc)

# ---------- Profile and password ----------
def render_profile(user: dict):
    hero(tr("kicker_account"), tr("profile_title"), tr("account_details"))
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.subheader(user.get("full_name", ""))
            st.markdown(f"<span class='pill'>{role_label(user.get('role','support_agent'))}</span>", unsafe_allow_html=True)
            st.caption(f"{tr('id')}: {user.get('id')}")
    with c2:
        st.subheader(tr("change_password"))
        with st.form("change_password_form"):
            current = st.text_input(tr("current_password"), type="password")
            new = st.text_input(tr("new_password"), type="password")
            confirm = st.text_input(tr("confirm_password"), type="password")
            submit = st.form_submit_button(tr("update_password"), use_container_width=True)
        if submit:
            if len(new) < 12: st.warning(tr("new_password"))
            elif new != confirm: st.warning(tr("confirm_password"))
            else:
                try:
                    api().post("/api/v1/auth/change-password", json={"current_password": current, "new_password": new})
                    st.success(tr("password_changed")); perform_logout()
                except Exception as exc: notify_error(exc)


def render_force_password_change(user: dict):
    apply_styles(st.session_state.lang)
    brand()
    hero(tr("kicker_security"), tr("change_password"), tr("must_change"))
    with st.form("mandatory_password_change"):
        current = st.text_input(tr("current_password"), type="password")
        new = st.text_input(tr("new_password"), type="password")
        confirm = st.text_input(tr("confirm_password"), type="password")
        submit = st.form_submit_button(tr("update_password"), use_container_width=True)
    if submit:
        if len(new) < 12: st.warning(tr("new_password"))
        elif new != confirm: st.warning(tr("confirm_password"))
        else:
            try:
                api().post("/api/v1/auth/change-password", json={"current_password": current, "new_password": new})
                st.success(tr("password_changed")); perform_logout()
            except Exception as exc: notify_error(exc)

# ---------- App entry ----------
def main():
    init_state()
    apply_styles(st.session_state.lang)
    if not st.session_state.access_token:
        render_login(); return
    user = load_current_user()
    if not user: return
    if user.get("must_change_password"):
        render_force_password_change(user); return
    render_sidebar(user)
    page = st.session_state.page
    if page == "overview": render_overview(user)
    elif page == "tickets":
        if st.session_state.selected_ticket_id:
            render_ticket_detail(int(st.session_state.selected_ticket_id))
        else: render_ticket_list()
    elif page == "new_ticket": render_create_ticket()
    elif page == "ai_studio": render_ai_studio()
    elif page == "knowledge": render_knowledge_base()
    elif page == "team": render_team()
    elif page == "profile": render_profile(user)
    else: render_overview(user)


if __name__ == "__main__":
    main()
