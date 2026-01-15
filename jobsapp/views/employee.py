from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import ListView, UpdateView
from django.views.decorators.http import require_POST

from accounts.forms import EmployeeProfileUpdateForm
from accounts.models import User
from jobsapp.decorators import user_is_employee
from jobsapp.models import Applicant, Favorite


@require_POST
@login_required(login_url=reverse_lazy("accounts:login"))
@user_is_employee
def withdraw_application(request, applicant_id):
    """Handle application withdrawal for pending applications."""
    try:
        applicant = Applicant.objects.get(id=applicant_id, user=request.user)

        # Check if application is still pending
        if applicant.status != 1:  # 1 = Pending
            return JsonResponse(
                {
                    "success": False,
                    "message": "You can only withdraw pending applications.",
                    "error_code": "INVALID_STATUS",
                },
                status=400,
            )

        # Update status to withdrawn (4)
        applicant.status = 4
        applicant.save()

        return JsonResponse(
            {"success": True, "message": "Application withdrawn successfully.", "applicant_id": applicant_id}
        )

    except Applicant.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Application not found.", "error_code": "NOT_FOUND"}, status=404
        )
    except Exception as e:
        print(f"Withdraw application error: {e}")  # For debugging
        return JsonResponse(
            {
                "success": False,
                "message": "An unexpected error occurred. Please try again.",
                "error_code": "SERVER_ERROR",
            },
            status=500,
        )


@method_decorator(login_required(login_url=reverse_lazy("accounts:login")), name="dispatch")
@method_decorator(user_is_employee, name="dispatch")
class EmployeeMyJobsListView(ListView):
    model = Applicant
    template_name = "jobs/employee/my-applications.html"
    context_object_name = "applicants"
    paginate_by = 6

    def get_queryset(self):
        self.queryset = (
            self.model.objects.select_related("job").filter(user_id=self.request.user.id).order_by("-created_at")
        )
        if (
            "status" in self.request.GET
            and len(self.request.GET.get("status")) > 0
            and int(self.request.GET.get("status")) > 0
        ):
            self.queryset = self.queryset.filter(status=int(self.request.GET.get("status")))
        return self.queryset


class EditProfileView(UpdateView):
    model = User
    form_class = EmployeeProfileUpdateForm
    context_object_name = "employee"
    template_name = "jobs/employee/edit-profile.html"
    success_url = reverse_lazy("accounts:employee-profile-update")

    @method_decorator(login_required(login_url=reverse_lazy("accounts:login")))
    @method_decorator(user_is_employee)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(self.request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        try:
            self.object = self.get_object()
        except Http404:
            raise Http404("User doesn't exists")
        # context = self.get_context_data(object=self.object)
        return self.render_to_response(self.get_context_data())

    def get_object(self, queryset=None):
        obj = self.request.user
        if obj is None:
            raise Http404("Job doesn't exists")
        return obj


@method_decorator(login_required(login_url=reverse_lazy("accounts:login")), name="dispatch")
@method_decorator(user_is_employee, name="dispatch")
class FavoriteListView(ListView):
    model = Favorite
    template_name = "jobs/employee/favorites.html"
    context_object_name = "favorites"

    def get_queryset(self):
        return self.model.objects.select_related("job__user").filter(soft_deleted=False, user=self.request.user)
