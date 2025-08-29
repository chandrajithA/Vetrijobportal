from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator
from .models import Job, JobCategory, SavedJob, Application
from .forms import CustomRegisterForm, CustomLoginForm, ApplicationForm


# ---------------- Home ----------------
def home(request):
    categories = JobCategory.objects.all()
    latest_jobs = Job.objects.select_related("category").order_by("-posted_at")[:6]
    total_jobs = Job.objects.count()  # get total job count

    return render(request, "portal/home.html", {
        "categories": categories,
        "latest_jobs": latest_jobs,
        "total_jobs": total_jobs,
        
    })


# ---------------- Job List ----------------
def job_list(request):
    category_id = request.GET.get("category")
    location = request.GET.get("location", "").strip()

    jobs = Job.objects.select_related("category").all()
    if category_id:
        jobs = jobs.filter(category_id=category_id)
    if location:
        jobs = jobs.filter(location__icontains=location)

    categories = JobCategory.objects.all()
    selected_category = int(category_id) if category_id and category_id.isdigit() else None

    saved_ids = set()
    if request.user.is_authenticated:
        saved_ids = set(SavedJob.objects.filter(user=request.user).values_list("job_id", flat=True))

    # ✅ Pagination (10 jobs per page, you can adjust)
    paginator = Paginator(jobs, 8)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "portal/job_list.html", {
        "page_obj": page_obj,
        "categories": categories,
        "selected_category": selected_category,
        "location": location,
        "saved_ids": saved_ids,
        "is_paginated": page_obj.has_other_pages(),
        
    })


# ---------------- Job Detail ----------------
def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)

    already_applied = False
    if request.user.is_authenticated:
        already_applied = Application.objects.filter(user=request.user, job=job).exists()

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to apply.")
            return redirect("portal:auth_toggle")

        if already_applied:
            messages.info(request, "You already applied to this job.")
            return redirect("portal:job_detail", pk=job.pk)

        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save(commit=False)
            app.user = request.user
            app.job = job
            app.save()
            messages.success(request, "Application submitted successfully!")
            return redirect("portal:job_detail", pk=job.pk)
    else:
        form = ApplicationForm()

    return render(request, "portal/job_detail.html", {
        "job": job,
        "form": form,
        "already_applied": already_applied
    })


# ---------------- Save Job ----------------
@login_required
def save_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    sj, created = SavedJob.objects.get_or_create(user=request.user, job=job)
    if created:
        messages.success(request, "Job saved.")
    else:
        messages.info(request, "This job is already in your saved list.")
    return redirect(request.META.get("HTTP_REFERER", "portal:job_list"))



# ---------------- Unsave Job ----------------
@login_required
def unsave_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    savedjob = SavedJob.objects.filter(user=request.user, job=job).first()
    if savedjob:
        savedjob.delete()
        messages.success(request, "Job unsaved.")
    else:
        messages.info(request, "This job is already unsaved from your list.")
    return redirect(request.META.get("HTTP_REFERER", "portal:job_list"))


# ---------------- Register  ----------------
def register_view(request):
    if request.user.is_authenticated:
        return redirect("portal:home")

    if request.method == "POST":
        form = CustomRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = form.cleaned_data["role"]  # Save role from checkbox
            user.save()
            login(request, user)
            messages.success(request, f"Welcome {user.username}, your account was created as {user.get_role_display()}!")
            return redirect("portal:home")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomRegisterForm()

    return render(request, "portal/register.html", {"form": form})



# ---------------- Register ----------------
def login_view(request):
    if request.user.is_authenticated:
        return redirect("portal:home")

    if request.method == "POST":
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name} {user.last_name}!")
            return redirect("portal:home")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = CustomLoginForm()

    return render(request, "portal/login.html", {"form": form})



# ---------------- Logout ----------------
@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("portal:home")