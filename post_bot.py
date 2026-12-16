import datetime
import os
import random
import time

from beem import Steem
from beem.account import Account
from beem.comment import Comment
from beem.discussions import Discussions_by_created

# =========================================================================
# GITHUB ACTIONS RUNTIME DELAY BUFFER
# =========================================================================
random_delay_seconds = random.randint(0, 0)
print(f"[DELAY] Sleeping {random_delay_seconds / 60:.1f} minutes ({random_delay_seconds}s) before running...")
time.sleep(random_delay_seconds)

# =========================================================================
# 1. CONFIGURATION
# =========================================================================
MY_ACCOUNT = "aanya-divya"
MIN_RC_THRESHOLD = 80.0
UPVOTE_WEIGHT = 3.0
FOOTER_IMAGE_URL = "https://cdn.steemitimages.com/DQmQLhkH3c4SFMLQ5ekSE6MA6BwuHyg7qJcoFRQkMHuuKH9/1000004864.png"
REWARD_PAGE_URL = "https://shorturl.at/00Pgu"

# Newcomer, post age & STEEM balance filters
MAX_POST_AGE_MINUTES = 180
MAX_ACCOUNT_AGE_DAYS = 300
MIN_STEEM_BALANCE = 0.0
MAX_STEEM_BALANCE = 90.0
ZERO_BAL_MIN_REWARD = 19.3
ZERO_BAL_MAX_REWARD = 73.0
SCAN_POST_LIMIT = 100

# Reply verification polling settings (Steem block time is ~3s)
REPLY_VERIFY_POLL_INTERVAL = 3.5
REPLY_VERIFY_MAX_WAIT_SECONDS = 21.0

STEEM_NODES = [
    "https://api.moecki.online",
    "https://api.campingclub.me",
    "https://api2.justyy.com",
    "https://api3.justyy.com",
]

# =========================================================================
# 2. PRESET COMMENT LIBRARIES (NATURAL, VARIED & SCENARIO-ADAPTABLE)
# =========================================================================

DOUBLED_COMMENT_TEMPLATES = [
    # Direct appreciation & balance match (Complete sentences, period-terminated)
    "Thank you for your ongoing activity on Steem, @{author}. Your current **{steem_balance:.3f} STEEM** balance qualifies for a 2x match of **{reward_str} STEEM**, claimable below.",
    "We appreciate your consistent contributions on Steem, @{author}. A 2x match on your **{steem_balance:.3f} STEEM** wallet balance makes **{reward_str} STEEM** available below.",
    "Your active presence on Steem is valued, @{author}. Based on your **{steem_balance:.3f} STEEM** balance, we have allocated **{reward_str} STEEM** (2x) for you to claim below.",
    "In recognition of your participation on Steem, @{author}, your **{steem_balance:.3f} STEEM** balance is matched 2x at **{reward_str} STEEM** below.",
    "Supporting active contributors like you is a priority, @{author}. With **{steem_balance:.3f} STEEM** in your wallet, you can claim **{reward_str} STEEM** (2x) below.",
    "Your steady engagement across Steem has been noted, @{author}. Holding **{steem_balance:.3f} STEEM** entitles your account to **{reward_str} STEEM** (2x) below.",
    "Active Steem members drive the ecosystem forward, @{author}. Your **{steem_balance:.3f} STEEM** balance unlocks a doubled allocation of **{reward_str} STEEM** below.",
    "We are pleased to recognize your work on Steem, @{author}. Because your wallet holds **{steem_balance:.3f} STEEM**, **{reward_str} STEEM** (2x) is ready to claim below.",
    "Your commitment to publishing on Steem stands out, @{author}. We have matched your **{steem_balance:.3f} STEEM** at 2x to provide **{reward_str} STEEM** below.",
    "Thank you for remaining an active voice on Steem, @{author}. Your account's **{steem_balance:.3f} STEEM** balance earns a 2x match of **{reward_str} STEEM** below.",

    # Concise & formal notices (Uniform colon-separated notice style)
    "Account notice for @{author}: your **{steem_balance:.3f} STEEM** balance qualifies for a 2x allocation of **{reward_str} STEEM**, claimable below.",
    "Balance match update for @{author}: holding **{steem_balance:.3f} STEEM** unlocks **{reward_str} STEEM** (2x) for your account below.",
    "Active participant allocation for @{author}: your **{steem_balance:.3f} STEEM** wallet balance is matched 2x to **{reward_str} STEEM** below.",
    "Support notification for @{author}: a 2x match on your **{steem_balance:.3f} STEEM** balance provides **{reward_str} STEEM** below.",
    "Allocation summary for @{author}: your **{steem_balance:.3f} STEEM** balance has been doubled to **{reward_str} STEEM**, ready to claim below.",
    "Eligibility notice for @{author}: your account holds **{steem_balance:.3f} STEEM**, qualifying you for **{reward_str} STEEM** (2x) below.",
    "Steem contributor match for @{author}: **{steem_balance:.3f} STEEM** matched at 2x equals **{reward_str} STEEM**, available to claim below.",
    "Account recognition for @{author}: your **{steem_balance:.3f} STEEM** balance earns a 2x match of **{reward_str} STEEM** below.",
    "Balance match confirmation for @{author}: **{reward_str} STEEM** (2x your **{steem_balance:.3f} STEEM** balance) is available below.",
    "Contributor support notice for @{author}: your **{steem_balance:.3f} STEEM** balance unlocks **{reward_str} STEEM** (2x) below.",

    # Recognition of content & engagement (Content-first openings)
    "Posts like this keep Steem engaging, @{author}. With **{steem_balance:.3f} STEEM** in your wallet, you can claim a 2x match of **{reward_str} STEEM** below.",
    "Consistent publishing strengthens the entire network, @{author}. Your **{steem_balance:.3f} STEEM** balance qualifies for **{reward_str} STEEM** (2x) below.",
    "Sharing quality updates on Steem deserves recognition, @{author}. Holding **{steem_balance:.3f} STEEM** makes **{reward_str} STEEM** (double your balance) claimable below.",
    "Regular contributors make Steem worth reading, @{author}. Your **{steem_balance:.3f} STEEM** wallet balance unlocks **{reward_str} STEEM** (2x) below.",
    "Effort put into original Steem content matters, @{author}. We are matching your **{steem_balance:.3f} STEEM** balance 2x to **{reward_str} STEEM** below.",
    "Strong community engagement starts with active authors, @{author}. Your **{steem_balance:.3f} STEEM** balance earns a 2x allocation of **{reward_str} STEEM** below.",
    "Thoughtful contributions add lasting value on Steem, @{author}. Because you hold **{steem_balance:.3f} STEEM**, **{reward_str} STEEM** (2x) is claimable below.",
    "Maintaining an active presence on Steem takes dedication, @{author}. With **{steem_balance:.3f} STEEM** available, you can claim **{reward_str} STEEM** (2x) below.",
    "Relevant, consistent posts keep readers coming back, @{author}. Your **{steem_balance:.3f} STEEM** balance qualifies you for **{reward_str} STEEM** (2x) below.",
    "Sustained participation is what keeps Steem thriving, @{author}. Holding **{steem_balance:.3f} STEEM** puts **{reward_str} STEEM** (2x) ready to claim below.",

    # Ecosystem support & stewardship (Action- and balance-first openings)
    "Holding **{steem_balance:.3f} STEEM** in an active account qualifies you for ecosystem support, @{author}. Claim your 2x match of **{reward_str} STEEM** below.",
    "To support active accounts on Steem, @{author}, we are matching your **{steem_balance:.3f} STEEM** balance 2x to **{reward_str} STEEM** below.",
    "A 2x allocation of **{reward_str} STEEM** is ready for your account, @{author}, reflecting your **{steem_balance:.3f} STEEM** balance and ongoing activity.",
    "Your wallet holds **{steem_balance:.3f} STEEM**, @{author}, which qualifies your active account for **{reward_str} STEEM** (2x) below.",
    "Active Steem accounts with **{steem_balance:.3f} STEEM** are eligible for our 2x match, @{author}. Your **{reward_str} STEEM** is claimable below.",
    "Matching your **{steem_balance:.3f} STEEM** balance at 2x provides **{reward_str} STEEM**, @{author}, in support of your continued activity on Steem.",
    "Your current balance of **{steem_balance:.3f} STEEM** qualifies for **{reward_str} STEEM** (2x) below, @{author}. Thank you for contributing to Steem.",
    "Supporting long-term Steem participants starts with direct backing, @{author}. Your **{steem_balance:.3f} STEEM** unlocks **{reward_str} STEEM** (2x) below.",
    "Double your **{steem_balance:.3f} STEEM** wallet balance with a **{reward_str} STEEM** allocation below, @{author}, as part of our active-user support.",
    "Your **{steem_balance:.3f} STEEM** balance has been matched 2x to **{reward_str} STEEM**, @{author}. Use the claim link below to collect it.",

    # Varied @author placement (Mid-sentence or end-anchored)
    "With **{steem_balance:.3f} STEEM** in your wallet, you can claim **{reward_str} STEEM** (2x your balance) below in recognition of your activity on Steem, @{author}.",
    "Your account currently holds **{steem_balance:.3f} STEEM**, @{author}, qualifying you for a 2x match of **{reward_str} STEEM** below.",
    "An allocation of **{reward_str} STEEM** is waiting below for you, @{author}, reflecting 2x your current **{steem_balance:.3f} STEEM** balance.",
    "Because your wallet holds **{steem_balance:.3f} STEEM**, @{author}, you can claim double that amount (**{reward_str} STEEM**) below.",
    "We are matching your **{steem_balance:.3f} STEEM** balance 2x to **{reward_str} STEEM** in appreciation of your contributions on Steem, @{author}.",
    "Your current **{steem_balance:.3f} STEEM** balance qualifies for a 2x match of **{reward_str} STEEM** below, @{author}.",
    "If you have not yet collected your active-user allocation, @{author}, your **{steem_balance:.3f} STEEM** doubles to **{reward_str} STEEM** below.",
    "You can claim **{reward_str} STEEM** below, @{author}, representing 2x your **{steem_balance:.3f} STEEM** balance in support of your Steem activity.",
    "As an active Steem participant holding **{steem_balance:.3f} STEEM**, @{author}, you have **{reward_str} STEEM** (2x) ready to claim below.",
    "Matching your **{steem_balance:.3f} STEEM** wallet balance at 2x makes **{reward_str} STEEM** claimable below, @{author}.",

    # Measured & understated support (Low-friction, matter-of-fact tone)
    "Your account holds **{steem_balance:.3f} STEEM**, @{author}, making **{reward_str} STEEM** (2x) available below whenever you are ready to claim.",
    "Your **{steem_balance:.3f} STEEM** balance has been matched 2x, @{author}, leaving **{reward_str} STEEM** ready for collection below.",
    "A 2x match on your **{steem_balance:.3f} STEEM** balance provides **{reward_str} STEEM** below, @{author}.",
    "With **{steem_balance:.3f} STEEM** in your wallet, @{author}, you can collect **{reward_str} STEEM** (2x) below.",
    "Your **{steem_balance:.3f} STEEM** balance earns a 2x match of **{reward_str} STEEM** below, @{author}, in recognition of your activity.",
    "Because you hold **{steem_balance:.3f} STEEM**, @{author}, you can claim **{reward_str} STEEM** (double your balance) below.",
    "We have matched your **{steem_balance:.3f} STEEM** at 2x, @{author}; your **{reward_str} STEEM** allocation is claimable below.",
    "In appreciation of your steady participation, @{author}, your **{steem_balance:.3f} STEEM** balance is matched 2x to **{reward_str} STEEM** below.",
    "Your **{steem_balance:.3f} STEEM** balance unlocks **{reward_str} STEEM** (2x) below, @{author}, as part of our contributor support.",
    "With **{steem_balance:.3f} STEEM** on your account, @{author}, **{reward_str} STEEM** (2x) is available to claim below.",

    # Courteous & service-oriented (Polite, clear call to action)
    "Thank you for contributing to Steem, @{author}. In support of active accounts, we have matched your **{steem_balance:.3f} STEEM** 2x to **{reward_str} STEEM** below.",
    "We appreciate your continued engagement on Steem, @{author}. Your **{steem_balance:.3f} STEEM** balance qualifies for a **{reward_str} STEEM** (2x) allocation below.",
    "Thank you for sharing your work on Steem, @{author}. Your **{steem_balance:.3f} STEEM** balance is matched 2x to **{reward_str} STEEM**, claimable below.",
    "We value your presence across Steem, @{author}. Because your wallet holds **{steem_balance:.3f} STEEM**, **{reward_str} STEEM** (2x) is ready for you below.",
    "Thank you for staying active on Steem, @{author}. A 2x match on your **{steem_balance:.3f} STEEM** gives you **{reward_str} STEEM** to claim below.",
    "We appreciate your ongoing posts on Steem, @{author}. Holding **{steem_balance:.3f} STEEM** means you can claim **{reward_str} STEEM** (2x) below.",
    "Thank you for your consistent participation on Steem, @{author}. We have applied a 2x match to your **{steem_balance:.3f} STEEM**, making **{reward_str} STEEM** available below.",
    "We value your regular contributions on Steem, @{author}. Your **{steem_balance:.3f} STEEM** balance doubles to **{reward_str} STEEM**, claimable below.",
    "Thank you for being an active contributor on Steem, @{author}. With **{steem_balance:.3f} STEEM** in your balance, **{reward_str} STEEM** (2x) is yours to claim below.",
    "We appreciate your sustained activity on Steem, @{author}. Your **{steem_balance:.3f} STEEM** earns a 2x match of **{reward_str} STEEM**, available below.",
]


ZERO_BALANCE_COMMENT_TEMPLATES = [
    # Casual & welcoming
    "Hey @{author}, welcome to Steem! Looks like your wallet is at **0.000 STEEM** right now, so we're starting you off with **{reward_str} STEEM** below.",
    "Welcome aboard, @{author}. Since you're starting from **0.000 STEEM**, there's a **{reward_str} STEEM** starter reward waiting for you below.",
    "Glad you joined Steem, @{author}! Your balance is currently **0.000 STEEM**, so we've set aside **{reward_str} STEEM** to get you going—claim it below.",
    "Hope you're enjoying Steem so far, @{author}. Since your wallet is at **0.000 STEEM**, you can pick up a **{reward_str} STEEM** starter reward right below.",
    "Nice to have you here, @{author}! Everyone starts at **0.000 STEEM**, so we're sending **{reward_str} STEEM** your way to kick things off. Claim below.",
    "Hey there @{author}, welcome! Your account is sitting at **0.000 STEEM**, which qualifies you for a **{reward_str} STEEM** newcomer drop below.",
    "Good to see you on Steem, @{author}. With **0.000 STEEM** in your wallet, you can grab a **{reward_str} STEEM** starter bonus right below.",
    "Welcome to the community, @{author}! Since you're at **0.000 STEEM**, we've lined up **{reward_str} STEEM** for you below to help get you started.",
    "Thanks for sharing on Steem, @{author}. Your wallet shows **0.000 STEEM**, so feel free to claim a **{reward_str} STEEM** starter reward below.",
    "Hey @{author}, just dropping by to say welcome! You're starting at **0.000 STEEM**, so there's **{reward_str} STEEM** ready for you to claim below.",

    # Short & direct
    "@{author}, since your wallet is at **0.000 STEEM**, you can claim a **{reward_str} STEEM** starter reward below. Welcome to Steem!",
    "Quick heads-up, @{author}: accounts at **0.000 STEEM** can claim a **{reward_str} STEEM** newcomer bonus—yours is ready below.",
    "Welcome to Steem, @{author}. You're starting at **0.000 STEEM**, so grab your **{reward_str} STEEM** starter reward below.",
    "@{author}, your balance is **0.000 STEEM** right now, which means **{reward_str} STEEM** is waiting for you to claim below.",
    "Starter reward for @{author}: since you're at **0.000 STEEM**, you can pick up **{reward_str} STEEM** right below.",
    "Just a quick note, @{author}—you can claim **{reward_str} STEEM** below to get off **0.000 STEEM**.",
    "@{author}, there's a **{reward_str} STEEM** newcomer starter drop waiting below since your wallet is at **0.000 STEEM**.",
    "Newcomer bonus for @{author}: starting at **0.000 STEEM** qualifies you for **{reward_str} STEEM** below.",
    "Passing along a **{reward_str} STEEM** starter reward to @{author} (since you're at **0.000 STEEM**). Claim it below.",
    "@{author}, you can claim **{reward_str} STEEM** below to get your wallet started from **0.000 STEEM**. Welcome!",

    # Friendly & encouraging
    "Appreciate you sharing this, @{author}. Since you're starting out at **0.000 STEEM**, we're giving you **{reward_str} STEEM** to get rolling—claim below.",
    "Always great to see new people posting here, @{author}. Your wallet's at **0.000 STEEM**, so grab a **{reward_str} STEEM** starter boost below.",
    "Thanks for putting this out there, @{author}! You're at **0.000 STEEM** right now, so we've got **{reward_str} STEEM** for you below.",
    "Keep doing your thing on Steem, @{author}. Starting from **0.000 STEEM**? Claim your **{reward_str} STEEM** newcomer reward below.",
    "Glad you're here, @{author}! To help you get off **0.000 STEEM**, there's a **{reward_str} STEEM** starter reward waiting below.",
    "Good seeing you active, @{author}. Since your account holds **0.000 STEEM**, you can collect **{reward_str} STEEM** right below.",
    "Thanks for contributing, @{author}. We're helping newcomers at **0.000 STEEM** get started—your **{reward_str} STEEM** is ready below.",
    "Happy to see you jumping into Steem, @{author}! With **0.000 STEEM** in your wallet, you can claim **{reward_str} STEEM** below.",
    "Nice to see you sharing on here, @{author}. Since you're at **0.000 STEEM**, feel free to pick up **{reward_str} STEEM** below.",
    "Keep at it, @{author}! Even at **0.000 STEEM**, you've got a **{reward_str} STEEM** starter reward waiting for you below.",

    # Conversational / community vibe
    "Hey @{author}, saw you're just getting started here. Since you're at **0.000 STEEM**, we're gifting you **{reward_str} STEEM**—claim link is below.",
    "Welcome to Steem, @{author}! Not sure if you knew, but accounts at **0.000 STEEM** can claim a **{reward_str} STEEM** starter reward below.",
    "Just passing through and wanted to welcome you, @{author}. Since your wallet is at **0.000 STEEM**, there's **{reward_str} STEEM** for you below.",
    "Hey @{author}, hope your first days on Steem are going well! You're at **0.000 STEEM**, so grab **{reward_str} STEEM** below to start your balance.",
    "Welcome, @{author}! As a little boost for new accounts at **0.000 STEEM**, we're offering **{reward_str} STEEM** right below.",
    "Good to run into your post, @{author}. Your balance sits at **0.000 STEEM**, so you can claim **{reward_str} STEEM** below.",
    "Hey @{author}, welcome to the platform! Your wallet shows **0.000 STEEM**, which gets you a **{reward_str} STEEM** starter reward below.",
    "Glad to have another voice on Steem, @{author}. Since you're starting with **0.000 STEEM**, **{reward_str} STEEM** is yours to claim below.",
    "Just a friendly welcome note, @{author}—since you're at **0.000 STEEM**, you can collect a **{reward_str} STEEM** starter bonus below.",
    "Hey @{author}, thanks for sharing! We're helping new accounts at **0.000 STEEM** get started with **{reward_str} STEEM**—claim below.",

    # Relaxed & varied @author placement
    "Since your wallet is at **0.000 STEEM** right now, you can claim a **{reward_str} STEEM** starter reward below—welcome to Steem, @{author}!",
    "Looks like you're starting from **0.000 STEEM**, @{author}, so we've got **{reward_str} STEEM** ready for you to claim below.",
    "There's a **{reward_str} STEEM** starter reward waiting below for you, @{author}, since your account is currently at **0.000 STEEM**.",
    "Starting out at **0.000 STEEM**, @{author}? You can pick up **{reward_str} STEEM** right below to get your wallet moving.",
    "We're kicking off your balance with **{reward_str} STEEM** since you're at **0.000 STEEM**, @{author}. Feel free to claim it below.",
    "Your account currently sits at **0.000 STEEM**, @{author}, which qualifies you for a **{reward_str} STEEM** newcomer reward below.",
    "If you haven't grabbed your starter bonus yet, @{author}, you can claim **{reward_str} STEEM** below (even at **0.000 STEEM**).",
    "You can collect **{reward_str} STEEM** below to get started from **0.000 STEEM**, @{author}. Welcome aboard!",
    "As a newcomer starting at **0.000 STEEM**, @{author}, you've got **{reward_str} STEEM** ready to claim right below.",
    "Here's **{reward_str} STEEM** to get you off **0.000 STEEM**, @{author}—just hit claim below whenever you're ready.",
]

# =========================================================================
# 3. ACCOUNT & BLOCKCHAIN SCANNING HELPERS
# =========================================================================
def parse_utc_datetime(raw_dt):
    if not raw_dt:
        return None
    if isinstance(raw_dt, datetime.datetime):
        dt = raw_dt
    else:
        dt_str = str(raw_dt).strip().replace("Z", "+00:00")
        dt = datetime.datetime.fromisoformat(dt_str)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone.utc)


def get_post_age_minutes(post):
    created_raw = post.get("created") or post.get("timestamp")
    created_dt = parse_utc_datetime(created_raw)
    if created_dt is None:
        return None
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    return (now_utc - created_dt).total_seconds() / 60.0


def get_account_age_days(acc):
    created_dt = parse_utc_datetime(acc.get("created"))
    if created_dt is None:
        return None
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    return (now_utc - created_dt).total_seconds() / 86400.0


def get_liquid_steem_balance(acc):
    try:
        balances = acc.balances
        if isinstance(balances, dict) and "STEEM" in balances:
            val = balances["STEEM"]
            return float(val.amount) if hasattr(val, "amount") else float(str(val).split()[0])
    except Exception as err:
        print(f"[SCAN] acc.balances read issue for @{acc.name}: {err}")

    try:
        raw_bal = acc.get("balance")
        if raw_bal is not None:
            return float(raw_bal.amount) if hasattr(raw_bal, "amount") else float(str(raw_bal).split()[0])
    except Exception as err:
        print(f"[SCAN] raw balance read issue for @{acc.name}: {err}")

    return None


def get_recently_commented_authors(blockchain_instance, limit=200):
    commented_authors = set()
    try:
        acc = Account(MY_ACCOUNT, blockchain_instance=blockchain_instance)
        for op in acc.get_account_history(-1, limit, only_ops=["comment"]):
            if op.get("author") == MY_ACCOUNT and op.get("parent_author"):
                commented_authors.add(op["parent_author"])
        print(f"[SCAN] Loaded {len(commented_authors)} recently commented authors to skip.")
    except Exception as err:
        print(f"[SCAN] Could not load recent comment history: {err}")
    return commented_authors


def already_commented(author, permlink, blockchain_instance):
    try:
        post_obj = Comment(f"@{author}/{permlink}", blockchain_instance=blockchain_instance)
        for reply in post_obj.get_replies():
            if reply.get("author") == MY_ACCOUNT:
                return True
    except Exception as err:
        print(f"[SCAN] Could not check replies on @{author}/{permlink}: {err}")
    return False


def _find_reply_on_instance(parent_author, parent_permlink, stm_instance):
    parent_obj = Comment(f"@{parent_author}/{parent_permlink}", blockchain_instance=stm_instance)
    parent_obj.refresh()
    for reply in parent_obj.get_replies():
        if reply.get("author") == MY_ACCOUNT:
            return reply.get("permlink") or "verified"
    return None


def verify_reply_exists(
    parent_author,
    parent_permlink,
    primary_stm,
    secondary_node_url=None,
    poll_interval=REPLY_VERIFY_POLL_INTERVAL,
    max_wait=REPLY_VERIFY_MAX_WAIT_SECONDS,
):
    secondary_stm = None
    if secondary_node_url and secondary_node_url != primary_stm.rpc.url:
        try:
            secondary_stm = Steem(
                node=[secondary_node_url],
                num_retries=1,
                num_retries_call=1,
                timeout=15,
            )
        except Exception as err:
            print(f"[VERIFY] Could not init secondary check node {secondary_node_url}: {err}")

    deadline = time.monotonic() + max_wait
    attempt = 0

    while True:
        attempt += 1
        time.sleep(poll_interval)

        for label, instance in (("primary", primary_stm), ("secondary", secondary_stm)):
            if instance is None:
                continue
            try:
                found_permlink = _find_reply_on_instance(parent_author, parent_permlink, instance)
                if found_permlink:
                    print(
                        f"[VERIFY] Confirmed reply ({found_permlink}) via {label} node "
                        f"({instance.rpc.url}) on attempt {attempt}."
                    )
                    return found_permlink
            except Exception as err:
                print(
                    f"[VERIFY] Poll attempt {attempt} ({label} node {instance.rpc.url}) "
                    f"on @{parent_author}/{parent_permlink} error: {err}"
                )

        if time.monotonic() >= deadline:
            break

    return None


def try_reply_on_post(target, comment_body, posting_key):
    ordered_nodes = list(STEEM_NODES)
    random.shuffle(ordered_nodes)

    for idx, node_url in enumerate(ordered_nodes):
        fallback_node_url = ordered_nodes[(idx + 1) % len(ordered_nodes)] if len(ordered_nodes) > 1 else None
        try:
            stm = Steem(
                node=[node_url],
                keys=[posting_key],
                num_retries=1,
                num_retries_call=1,
                timeout=15,
            )
            parent_comment = Comment(
                f"@{target['author']}/{target['permlink']}",
                blockchain_instance=stm,
            )
            print(
                f"[COMMENT] Broadcasting reply via {node_url} "
                f"on @{target['author']}/{target['permlink']}..."
            )
            parent_comment.reply(
                body=comment_body,
                title="",
                author=MY_ACCOUNT,
            )
            print(
                f"[COMMENT] Broadcast accepted by {node_url}; polling up to "
                f"{REPLY_VERIFY_MAX_WAIT_SECONDS:.0f}s for indexing confirmation..."
            )

            verified_permlink = verify_reply_exists(
                target["author"],
                target["permlink"],
                stm,
                secondary_node_url=fallback_node_url,
            )
            if verified_permlink:
                return stm, verified_permlink

            print(
                f"[WARN] Reply broadcast via {node_url} was not indexed within "
                f"{REPLY_VERIFY_MAX_WAIT_SECONDS:.0f}s; trying next node..."
            )
        except Exception as err:
            print(f"[COMMENT] Broadcast failed on {node_url}: {err}")

    return None, None


def find_newcomer_posts(blockchain_instance):
    print(
        f"[SCAN] Scanning latest {SCAN_POST_LIMIT} blockchain posts "
        f"(post age < {MAX_POST_AGE_MINUTES}m, account age <= {MAX_ACCOUNT_AGE_DAYS}d, "
        f"STEEM in [{MIN_STEEM_BALANCE}, {MAX_STEEM_BALANCE}])..."
    )
    recently_commented = get_recently_commented_authors(blockchain_instance)
    checked_authors = set()
    candidates = []
    scanned_count = 0

    try:
        discussions = Discussions_by_created(
            {"limit": SCAN_POST_LIMIT, "tag": ""},
            blockchain_instance=blockchain_instance,
        )
        for post in discussions:
            scanned_count += 1
            author = str(post.get("author") or "").strip()
            permlink = str(post.get("permlink") or "").strip()

            if not author or not permlink or author == MY_ACCOUNT:
                continue

            post_age_mins = get_post_age_minutes(post)
            if post_age_mins is None or post_age_mins >= MAX_POST_AGE_MINUTES:
                continue

            if author in checked_authors:
                continue
            checked_authors.add(author)

            if author in recently_commented:
                print(f"[SCAN] Skip @{author}: already commented on this author recently.")
                continue

            try:
                acc = Account(author, blockchain_instance=blockchain_instance)
            except Exception as err:
                print(f"[SCAN] Could not load @{author}: {err}")
                continue

            age_days = get_account_age_days(acc)
            if age_days is None or age_days > MAX_ACCOUNT_AGE_DAYS:
                continue

            steem_balance = get_liquid_steem_balance(acc)
            if steem_balance is None:
                continue

            if not (MIN_STEEM_BALANCE <= steem_balance <= MAX_STEEM_BALANCE):
                continue

            if already_commented(author, permlink, blockchain_instance):
                print(f"[SCAN] Skip @{author}/{permlink}: already commented.")
                continue

            print(
                f"[SCAN] Candidate newcomer @{author}/{permlink} "
                f"(post_age={post_age_mins:.1f}m, acc_age={age_days:.1f}d, balance={steem_balance:.3f} STEEM)"
            )
            candidates.append({
                "author": author,
                "permlink": permlink,
                "steem_balance": steem_balance,
                "age_days": age_days,
                "post_age_mins": post_age_mins,
            })

        print(f"[SCAN] Checked {scanned_count} posts; found {len(candidates)} candidate(s).")
    except Exception as err:
        print(f"[SCAN] Error during blockchain scan: {err}")

    return candidates

# =========================================================================
# 4. COMMENT BUILDER (LIGHTWEIGHT, CROSS-PLATFORM BUTTON & FOOTER)
# =========================================================================
def build_comment_body(target):
    steem_balance = target["steem_balance"]
    current_year = datetime.datetime.now(datetime.timezone.utc).year

    if steem_balance <= 0.0:
        reward_steem = round(random.uniform(ZERO_BAL_MIN_REWARD, ZERO_BAL_MAX_REWARD), 3)
        reward_str = f"{reward_steem:.3f}"
        template = random.choice(ZERO_BALANCE_COMMENT_TEMPLATES)
    else:
        reward_steem = steem_balance * 2.0
        reward_str = f"{reward_steem:.3f}"
        template = random.choice(DOUBLED_COMMENT_TEMPLATES)

    message = template.format(
        author=target["author"],
        steem_balance=steem_balance,
        reward_str=reward_str,
    )

    claim_button = (
        f'<center>\n'
        f'  <table>\n'
        f'    <tr>\n'
        f'      <th><a href="{REWARD_PAGE_URL}">&#127873; Claim {reward_str} STEEM Reward</a></th>\n'
        f'    </tr>\n'
        f'  </table>\n'
        f'</center>'
    )

    footer_block = (
        f'<hr />\n'
        f'<div class="pull-left">\n'
        f'  <sub>Curated by @{MY_ACCOUNT} ©Steemit™ {current_year}</sub>\n'
        f'</div>\n'
        f'<div class="pull-right">\n'
        f'  <img src="{FOOTER_IMAGE_URL}" width="110" alt="EGM" />\n'
        f'</div>'
    )

    return f"{message}\n\n{claim_button}\n\n{footer_block}"

# =========================================================================
# 5. MAIN EXECUTION
# =========================================================================
print("[BOOT] Starting Steem newcomer curation commenting bot...")
MY_PRIVATE_POSTING_KEY = os.getenv("STEEM_POSTING_KEY")
if not MY_PRIVATE_POSTING_KEY:
    print("[BOOT] Error: STEEM_POSTING_KEY secret is missing!")
    exit(1)

try:
    print(f"[STEEM] Connecting to {len(STEEM_NODES)} RPC nodes for @{MY_ACCOUNT}...")
    stm = Steem(
        node=STEEM_NODES,
        keys=[MY_PRIVATE_POSTING_KEY],
        num_retries=1,
        num_retries_call=1,
        timeout=15,
    )
    print(f"[STEEM] Active node: {stm.rpc.url}")

    account_info = Account(MY_ACCOUNT, blockchain_instance=stm)
    rc_manabar = account_info.get_rc_manabar()
    current_rc = (rc_manabar["current_mana"] / rc_manabar["max_mana"]) * 100
    print(f"[STEEM] @{MY_ACCOUNT} Resource Credits: {current_rc:.2f}% (min required: {MIN_RC_THRESHOLD:.2f}%)")

    if current_rc < MIN_RC_THRESHOLD:
        print(f"[HALT] Safety Halt: RC ({current_rc:.2f}%) below {MIN_RC_THRESHOLD}%.")
        exit(0)

    candidates = find_newcomer_posts(stm)
    if not candidates:
        print("[HALT] No eligible newcomer post found this run. Exiting cleanly.")
        exit(0)

    posted = False
    for target in candidates:
        comment_body = build_comment_body(target)
        active_stm, used_permlink = try_reply_on_post(target, comment_body, MY_PRIVATE_POSTING_KEY)
        if not used_permlink:
            print(f"[WARN] Could not verify comment on @{target['author']}/{target['permlink']}; trying next candidate...")
            continue

        print(f"[COMMENT] Verified comment ({used_permlink}) on @{target['author']}/{target['permlink']}!")
        posted = True

        try:
            print(f"[VOTE] Upvoting @{target['author']}/{target['permlink']} with {UPVOTE_WEIGHT:.1f}% weight...")
            target_post = Comment(
                f"@{target['author']}/{target['permlink']}",
                blockchain_instance=active_stm or stm,
            )
            target_post.upvote(weight=UPVOTE_WEIGHT, voter=MY_ACCOUNT)
            print(f"[VOTE] Successfully upvoted @{target['author']}/{target['permlink']} ({UPVOTE_WEIGHT:.1f}%)!")
        except Exception as vote_err:
            print(f"[VOTE] Warning: Upvote failed on @{target['author']}/{target['permlink']}: {vote_err}")
        break

    if not posted:
        print("[HALT] Could not post/verify on any candidate in this run. Exiting cleanly.")
        exit(0)

except Exception as e:
    print(f"[CRITICAL] CRITICAL ERROR: {e}")
    exit(1)
