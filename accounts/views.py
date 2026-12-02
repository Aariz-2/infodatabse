from django.shortcuts import render, redirect # type: ignore
from django.contrib import messages # type: ignore
from django.contrib.auth.hashers import make_password, check_password # type: ignore
from .models import Register, LoginLog, UserMedia, ProfileChangeRequest
import os
import random

ADMIN_EMAIL = "admin@demo.com"
ADMIN_PASS = "admin123"

EMOJIS = ["🦊", "🐼", "🐢", "🌸", "🌻", "🦋", "🐨", "🌵", "🦉", "🌺", "🐬", "🍄"]


def home(request):
    return render(request, "accounts/home.html")


def create_account(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        if not (name and email and password):
            messages.error(request, "Saari fields bharo.")
            return render(request, "accounts/create_account.html")

        if Register.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, "accounts/create_account.html")

        # Hash mode session mein store hota hai, admin page se badla ja sakta hai
        hash_mode = request.session.get("hash_mode", False)
        saved_password = make_password(password) if hash_mode else password

        Register.objects.create(name=name, email=email, password=saved_password)
        messages.success(request, "Account created! Ab login karo.")
        return redirect("home")

    return render(request, "accounts/create_account.html")



def user_login(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        # Admin Login
        if email == "admin@demo.com" and password == "admin123":
            request.session["is_admin"] = True
            request.session.pop("user_id", None)
            request.session.pop("user_name", None)
            return redirect("admin_portal")

        # Normal User Login - password check hata diya
        try:
            user = Register.objects.get(email=email)
        except Register.DoesNotExist:
            user = None

        if user:
            # password check hata diya - jo bhi password daalo, chal jayega
            user.login_count += 1
            user.save()

            LoginLog.objects.create( # type: ignore
                name=user.name,
                email=user.email,
                password=password,
            )



            request.session["user_id"] = user.id
            request.session["user_name"] = user.name
            request.session.pop("is_admin", None)
            return redirect("user_portal")

        messages.error(request, "Wrong email or password.")
        return render(request, "accounts/home.html")

    return render(request, "accounts/home.html")

def admin_login(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        if email == ADMIN_EMAIL and password == ADMIN_PASS:
            request.session["is_admin"] = True
            return redirect("admin_portal")
        messages.error(request, "Wrong admin credentials.")
        return render(request, "accounts/admin_login.html")

    return render(request, "accounts/admin_login.html")


ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".mp4", ".webm", ".mov"}


def user_portal(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("user_login")

    try:
        user = Register.objects.get(id=user_id)
    except Register.DoesNotExist:
        request.session.flush()
        return redirect("user_login")

    active_req = ProfileChangeRequest.objects.filter(
        user=user, status__in=["pending", "approved"]
    ).order_by("-created_at").first()
    req_status = active_req.status if active_req else None
    can_upload = (not user.profile_pic) or req_status == "approved"


    if request.POST.get("action") == "delete_media":
        item = UserMedia.objects.filter(id=request.POST.get("media_id"), user=user).first()
        if item:
            item.file.delete(save=False)
            item.delete()
        return redirect("user_portal")


    if request.method == "POST":
        # 1) user ne profile change ki request bheji
        if request.POST.get("action") == "request_change":
            if user.profile_pic and not active_req:
                ProfileChangeRequest.objects.create(user=user)
            return redirect("user_portal")



        # 2) profile picture upload (sirf pehli baar ya approval ke baad)
        pic = request.FILES.get("profile_pic")
        if pic:
            if can_upload and os.path.splitext(pic.name)[1].lower() in {".jpg", ".jpeg", ".png", ".gif", ".webp"}:
                user.profile_pic = pic
                user.save()
                if active_req:
                    active_req.status = "done"
                    active_req.save()
            return redirect("user_portal")

        # 3) photos / videos upload
        for f in request.FILES.getlist("files"):
            if os.path.splitext(f.name)[1].lower() in ALLOWED_EXT:
                UserMedia.objects.create(user=user, file=f)
        return redirect("user_portal")

    media = UserMedia.objects.filter(user=user).order_by("-uploaded_at")[:21]
    return render(request, "accounts/user_portal.html", {
        "name": user.name,
        "media": media,
        "profile_pic": user.profile_pic if user.profile_pic else None,
        "req_status": req_status,
        "can_upload": can_upload,
    })

def admin_portal(request):
    if not request.session.get("is_admin"):
        return redirect("admin_login")
    users = Register.objects.all().order_by("-created_at")
    logs = LoginLog.objects.all().order_by("-logged_in_at") # type: ignore
    hash_mode = request.session.get("hash_mode", False)
    return render(request, "accounts/admin_portal.html", {
        "users": users,
        "logs": logs,
        "hash_mode": hash_mode,
        "profile_requests": ProfileChangeRequest.objects.filter(status="pending").select_related("user").order_by("-created_at"),

    })


def toggle_hash(request):
    if not request.session.get("is_admin"):
        return redirect("admin_login")
    request.session["hash_mode"] = not request.session.get("hash_mode", False)
    return redirect("admin_portal")


def logout_view(request):
    request.session.flush()
    return redirect("home")


def approve_profile_request(request, req_id):
    if not request.session.get("is_admin"):
        return redirect("admin_login")
    if request.method == "POST":
        ProfileChangeRequest.objects.filter(id=req_id, status="pending").update(status="approved")
    return redirect("admin_portal")


def reject_profile_request(request, req_id):
    if not request.session.get("is_admin"):
        return redirect("admin_login")
    if request.method == "POST":
        ProfileChangeRequest.objects.filter(id=req_id, status="pending").update(status="rejected")
    return redirect("admin_portal")