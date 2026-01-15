from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponseRedirect, JsonResponse, HttpResponseNotAllowed
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.generic import CreateView, DetailView, ListView, TemplateView
from django.shortcuts import get_object_or_404

from ..decorators import user_is_employee
from ..forms import ApplyJobForm
from ..models import Applicant, Favorite, Job
from categories.models import Category

# from hr_system.models import Job as HRJob  # Import HR system Job model - commented out for local dev


class HomeView(ListView):
    model = Job  # Use regular Job model
    template_name = "home.html"
    context_object_name = "jobs"

    def get_queryset(self):
        return self.model.objects.unfilled().order_by("-created_at")[:6]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get trending jobs (recently posted)
        context["trendings"] = self.model.objects.filter(
            created_at__gte=timezone.now() - timezone.timedelta(days=30)
        ).order_by("-created_at")[:3]
        return context


class AboutUsView(TemplateView):
    template_name = "about_us.html"


class SearchView(ListView):
    model = Job
    template_name = "jobs/search.html"
    context_object_name = "jobs"

    def get_queryset(self):
        queryset = self.model.objects.unfilled()
        position = self.request.GET.get("position", "").strip()
        location = self.request.GET.get("location", "").strip()

        # Apply filters only if values are provided
        if position:
            queryset = queryset.filter(title__icontains=position)
        if location:
            queryset = queryset.filter(location__icontains=location)

        # If no filters applied, return all unfilled jobs (default behavior)
        return queryset.order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Preserve search values in form
        context["search_position"] = self.request.GET.get("position", "")
        context["search_location"] = self.request.GET.get("location", "")
        return context


class JobListView(ListView):
    model = Job
    template_name = "jobs/jobs.html"
    context_object_name = "jobs"
    paginate_by = 5

    def get_queryset(self):
        queryset = self.model.objects.unfilled()

        # Filter by category if provided
        category = self.request.GET.get("category", "").strip()
        if category:
            # Category-job mapping for professional filtering
            category_mappings = {
                "it": [
                    "Software Engineer",
                    "Developer",
                    "Programmer",
                    "IT",
                    "Technology",
                    "Web",
                    "Mobile",
                    "Backend",
                    "Frontend",
                ],
                "data-science": [
                    "Data Scientist",
                    "Data Analyst",
                    "Analytics",
                    "Machine Learning",
                    "ML",
                    "AI",
                    "Data Science",
                ],
                "testing": ["QA", "Quality Assurance", "Tester", "Testing", "Test Engineer", "Automation"],
                "engineering": ["Engineer", "Engineering", "Mechanical", "Electrical", "Civil", "Chemical"],
                "operations": ["Operations", "Operations Manager", "Operations Lead", "DevOps", "Site Reliability"],
                "customer-support": [
                    "Customer Support",
                    "Support",
                    "Customer Service",
                    "Help Desk",
                    "Technical Support",
                ],
                "design": ["Designer", "UX", "UI", "Design", "Graphic", "Creative", "Visual"],
                "consulting": ["Consultant", "Consulting", "Advisory", "Strategy", "Management Consultant"],
            }

            # Get the keywords for the selected category
            keywords = category_mappings.get(category.lower(), [])
            if keywords:
                # Create a Q object for case-insensitive title matching
                from django.db.models import Q

                title_filter = Q()
                for keyword in keywords:
                    title_filter |= Q(title__icontains=keyword)

                # Also check category field if it exists
                if hasattr(self.model, "category"):
                    category_filter = Q()
                    for keyword in keywords:
                        category_filter |= Q(category__icontains=keyword)
                    title_filter |= category_filter

                queryset = queryset.filter(title_filter)

        return queryset

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        data["total_jobs"] = self.get_queryset().count()
        data["active_category"] = self.request.GET.get("category", "").strip()
        return data


class JobDetailsView(DetailView):
    model = Job
    template_name = "jobs/details.html"
    context_object_name = "job"
    pk_url_kwarg = "id"

    def get_object(self, queryset=None):
        obj = super(JobDetailsView, self).get_object(queryset=queryset)
        if obj is None:
            raise Http404("Job doesn't exists")
        return obj

    def get(self, request, *args, **kwargs):
        try:
            self.object = self.get_object()
        except Http404:
            # raise error
            raise Http404("Job doesn't exists")
        context = self.get_context_data(object=self.object)
        return self.render_to_response(context)


class ApplicationSuccessView(TemplateView):
    template_name = "jobs/application_success.html"

    @method_decorator(login_required(login_url=reverse_lazy("accounts:login")))
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(self.request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get application data from session or URL parameters
        job_title = self.request.GET.get("job_title", "Job Position")
        company_name = self.request.GET.get("company_name", "Company Name")

        # HR Contact details (in production, this would come from the job/company data)
        hr_contact = {
            "name": "John Smith",
            "role": "HR Manager",
            "message": "HR will contact you soon",
            "email": "hr@company.com",
            "phone": "+91-9876543210",
        }

        context.update(
            {
                "job_title": job_title,
                "company_name": company_name,
                "hr_contact": hr_contact,
            }
        )

        return context


class ApplyJobView(CreateView):
    model = Applicant
    form_class = ApplyJobForm
    slug_field = "job_id"
    slug_url_kwarg = "job_id"

    @method_decorator(login_required(login_url=reverse_lazy("accounts:login")))
    @method_decorator(user_is_employee)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(self.request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        return HttpResponseNotAllowed(self._allowed_methods())

    def post(self, request, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            # Check if user already applied
            applicant = Applicant.objects.filter(user_id=self.request.user.id, job_id=self.kwargs["job_id"])
            if applicant:
                messages.info(self.request, "You already applied for this job")
                return HttpResponseRedirect(self.get_success_url())

            # Save applicant
            form.instance.user = self.request.user
            applicant = form.save()

            # Redirect to success page with job details
            success_url = reverse_lazy("jobs:application-success")
            success_url += f"?job_title={applicant.job.title}&company_name={applicant.job.company_name}"

            return HttpResponseRedirect(success_url)
        else:
            return HttpResponseRedirect(reverse_lazy("jobs:home"))

    def get_success_url(self):
        return reverse_lazy("jobs:jobs-detail", kwargs={"id": self.kwargs["job_id"]})

    def form_valid(self, form):
        return super().form_valid(form)


class CategoryJobsView(ListView):
    model = Job
    template_name = "jobs/category_jobs.html"
    context_object_name = "jobs"
    paginate_by = 10

    def get_queryset(self):
        # Get category by slug from URL
        category_slug = self.kwargs.get("slug")
        self.category = get_object_or_404(Category, slug=category_slug)

        # Filter jobs by category and ensure they're not filled
        return self.model.objects.filter(category=self.category, filled=False).order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["category"] = self.category
        context["total_jobs"] = self.get_queryset().count()
        return context


def favorite(request):
    if not request.user.is_authenticated:
        return JsonResponse(data={"auth": False, "status": "error"})

    job_id = request.POST.get("job_id")
    user_id = request.user.id
    try:
        fav = Favorite.objects.get(job_id=job_id, user_id=user_id, soft_deleted=False)
        if fav:
            fav.soft_deleted = True
            fav.save()
            return JsonResponse(
                data={"auth": True, "status": "removed", "message": "Job removed from your favorite list"}
            )
    except Favorite.DoesNotExist:
        Favorite.objects.create(job_id=job_id, user_id=user_id)
        return JsonResponse(data={"auth": True, "status": "added", "message": "Job added to your favorite list"})
