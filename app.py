"""SwiftDrop - Flask web application.

Routes are thin: all business logic goes through DeliveryFacade (Facade pattern).
Run:  python app.py   ->  http://127.0.0.1:5000
"""
import os

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

from core.catalog import CATALOG, get_product
from core.facade import DeliveryFacade
from core.notifications import CHANNEL_ICONS, NotifierFactory
from core.order_state import FLOW, InvalidTransition
from core.payments import PAYMENT_METHODS
from core.pricing import STRATEGIES
from core.validation import ValidationError
from i18n import DEFAULT_LANG, LANGUAGES, money, translate
from patterns_info import get_patterns

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "swiftdrop-dev-secret")

facade = DeliveryFacade()
FORM_FIELDS = ("name", "phone", "email", "address", "delivery", "payment", "prescription")


# ------------------------------------------------------------------ helpers
def lang():
    code = session.get("lang", DEFAULT_LANG)
    return code if code in LANGUAGES else DEFAULT_LANG


def t(key, **params):
    return translate(lang(), key, **params)


def cart_items():
    items = []
    for pid, qty in session.get("cart", {}).items():
        product = get_product(pid)
        if product and qty > 0:
            items.append((product, qty))
    return items


def safe_next(default):
    target = request.form.get("next") or request.referrer or default
    return target if target.startswith("/") or target.startswith(request.host_url) else default


@app.context_processor
def inject_globals():
    return {
        "t": t,
        "lang": lang(),
        "cart_count": sum(session.get("cart", {}).values()),
        "channel_icons": CHANNEL_ICONS,
    }


app.add_template_filter(money, "money")


# ------------------------------------------------------------------- pages
@app.route("/")
def index():
    cat = request.args.get("cat", "all")
    products = [p for p in CATALOG if cat == "all" or p.category == cat]
    return render_template("index.html", products=products, cat=cat, stats=facade.stats())


@app.post("/cart/add/<pid>")
def cart_add(pid):
    product = get_product(pid) or abort(404)
    cart = session.get("cart", {})
    cart[pid] = cart.get(pid, 0) + 1
    session["cart"] = cart
    flash(t("flash.added", name=product.title(lang())), "success")
    return redirect(safe_next(url_for("index")))


@app.post("/cart/update/<pid>")
def cart_update(pid):
    cart = session.get("cart", {})
    delta = int(request.form.get("delta", 0))
    cart[pid] = max(0, cart.get(pid, 0) + delta)
    if cart[pid] == 0 or request.form.get("remove"):
        cart.pop(pid, None)
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/cart")
def cart():
    items = cart_items()
    subtotal = sum(p.price * q for p, q in items)
    form = session.get("form", {})
    return render_template(
        "cart.html",
        items=items,
        subtotal=subtotal,
        strategies=STRATEGIES.values(),
        payments=PAYMENT_METHODS.values(),
        channels=NotifierFactory.channels(),
        needs_rx=any(p.needs_prescription for p, _ in items),
        form=form,
        selected_channels=form.get("channels", ["email", "sms"]),
    )


@app.post("/checkout")
def checkout():
    data = {f: request.form.get(f, "") for f in FORM_FIELDS}
    channels = request.form.getlist("channels")
    session["form"] = {**data, "channels": channels}  # keep values if validation fails
    try:
        order = facade.place_order(cart_items(), channels=channels, lang=lang(), **data)
    except ValidationError as err:
        flash(t(err.code, **err.params), "error")
        return redirect(url_for("cart"))

    session["cart"] = {}
    if order.status == "paid":
        flash(t("flash.order_created", id=order.id), "success")
    else:
        flash(t("flash.payment_failed", id=order.id), "warning")
    return redirect(url_for("order_view", order_id=order.id))


@app.route("/order/<int:order_id>")
def order_view(order_id):
    try:
        order = facade.get(order_id)
    except KeyError:
        abort(404)
    return render_template("order.html", order=order, flow=FLOW)


@app.post("/order/<int:order_id>/<action>")
def order_action(order_id, action):
    try:
        ok = facade.advance(order_id, action)
    except KeyError:
        abort(404)
    except InvalidTransition:
        flash(t("flash.invalid"), "error")
    else:
        if action == "pay" and not ok:
            flash(t("flash.payment_failed", id=order_id), "warning")
        else:
            flash(t("flash.done", action=t(f"action.{action}")), "success")
    return redirect(url_for("order_view", order_id=order_id))


@app.route("/orders")
def orders():
    return render_template("orders.html", orders=facade.all_orders(),
                           stats=facade.stats(), events=facade.recent_events())


@app.route("/patterns")
def patterns():
    return render_template("patterns.html", patterns=get_patterns())


@app.route("/lang/<code>")
def set_lang(code):
    if code in LANGUAGES:
        session["lang"] = code
    return redirect(safe_next(url_for("index")))


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
