from django.shortcuts import render, redirect, get_object_or_404

from django.contrib.auth import authenticate, login, logout

from django.contrib import messages

from django.utils import timezone

from datetime import date, timedelta

from .models import CustomUser, Agency, Area, Worker, PickupRequest, Complaint, Notification, Feedback







# Helper for notifications

def create_notification(user, message, notification_type='OTHER', related_pickup=None):

    Notification.objects.create(

        user=user,

        message=message,

        notification_type=notification_type,

        related_pickup=related_pickup

    )



# Create your views here.

def index(request):

    return render(request, 'index3.html')



def about(request):

    return render(request, 'about.html')



def contact(request):

    return render(request, 'contact.html')



def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')

        password = request.POST.get('password')

        

        # Try to find user by username or email

        try:

            # Check if input is email

            if '@' in username:

                user_obj = CustomUser.objects.get(email=username)

                username = user_obj.username

        except CustomUser.DoesNotExist:

            pass

        

        # Authenticate using Django's built-in auth

        user = authenticate(request, username=username, password=password)

        

        if user is not None:

            # Check if user is AGENCY role and needs approval

            if user.role == 'AGENCY':

                try:

                    agency = Agency.objects.get(user=user)

                    if agency.status == 'PENDING':

                        return render(request, 'login.html', {

                            'error': 'Your agency registration is pending approval. Please wait for admin approval.'

                        })

                    elif agency.status == 'REJECTED':

                        return render(request, 'login.html', {

                            'error': f'Your agency registration was rejected. Reason: {agency.rejection_reason}'

                        })

                except Agency.DoesNotExist:

                    return render(request, 'login.html', {

                        'error': 'Agency profile not found. Please contact support.'

                    })

            

            login(request, user)

            # Store role in session for easy access

            request.session['role'] = user.role

            

            if user.role == 'ADMIN':

                return redirect('admin_dashboard')

            elif user.role == 'AGENCY':

                return redirect('agency_dashboard')

            

            return redirect('user_dashboard')

        else:

            return render(request, 'login.html', {'error': 'Invalid username or password'})

    

    return render(request, 'login.html')



def admin_dashboard(request):

    # Basic protection

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    # Get stats for dashboard

    total_agencies = Agency.objects.count()

    pending_agencies = Agency.objects.filter(status='PENDING').count()

    approved_agencies = Agency.objects.filter(status='APPROVED').count()

    total_users = CustomUser.objects.filter(role='USER').count()

    total_areas = Area.objects.count()

    

    context = {

        'total_agencies': total_agencies,

        'pending_agencies': pending_agencies,

        'approved_agencies': approved_agencies,

        'total_users': total_users,

        'total_areas': total_areas,

    }

    return render(request, 'custom_admin/dashboard.html', context)



def register_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')

        email = request.POST.get('email')

        password = request.POST.get('password')

        confirm_password = request.POST.get('confirm_password')

        role = request.POST.get('role', 'user').upper()

        full_name = request.POST.get('full_name', '')

        phone = request.POST.get('phone', '')

        address = request.POST.get('address', '')

        

        # Agency specific fields

        agency_name = request.POST.get('agency_name', '')

        registration_number = request.POST.get('registration_number', '')

        

        # Validate passwords match

        if password != confirm_password:

            return render(request, 'register.html', {'error': 'Passwords do not match'})

        

        # Check if username exists

        if CustomUser.objects.filter(username=username).exists():

            return render(request, 'register.html', {'error': 'Username already exists'})

        

        # Check if email exists

        if CustomUser.objects.filter(email=email).exists():

            return render(request, 'register.html', {'error': 'Email already exists'})

        

        # If registering as agency, validate agency fields

        if role == 'AGENCY':

            if not agency_name or not registration_number:

                return render(request, 'register.html', {'error': 'Agency name and registration number are required'})

            

            # Check if registration number already exists

            if Agency.objects.filter(registration_number=registration_number).exists():

                return render(request, 'register.html', {'error': 'This registration number is already registered'})

        

        # Create user using create_user (hashes password properly)

        user = CustomUser.objects.create_user(

            username=username,

            email=email,

            password=password,

            role=role,

            full_name=full_name,

            phone=phone,

            address=address,

            plain_password=password  # Store plain text password as requested

        )

        

        # If user is registering as agency, create Agency profile

        if role == 'AGENCY':

            Agency.objects.create(

                user=user,

                agency_name=agency_name,

                registration_number=registration_number,

                contact_person=full_name,

                contact_email=email,

                contact_phone=phone,

                office_address=address,

                status='PENDING'  # Requires admin approval

            )

            messages.info(request, 'Your agency registration is pending approval. You will be able to login once approved by admin.')

        

        return redirect('login')

    

    return render(request, 'register.html')





def logout_view(request):

    logout(request)

    return redirect('index')





# ===================== ADMIN AGENCY MANAGEMENT =====================



def admin_agencies_list(request):

    """List all agencies with filter options"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    status_filter = request.GET.get('status', 'all')

    

    if status_filter == 'all':

        agencies = Agency.objects.all().order_by('-created_at')

    else:

        agencies = Agency.objects.filter(status=status_filter.upper()).order_by('-created_at')

    

    context = {

        'agencies': agencies,

        'status_filter': status_filter,

        'pending_count': Agency.objects.filter(status='PENDING').count(),

        'approved_count': Agency.objects.filter(status='APPROVED').count(),

        'rejected_count': Agency.objects.filter(status='REJECTED').count(),

    }

    return render(request, 'custom_admin/agencies_list.html', context)





def admin_agency_detail(request, agency_id):

    """View agency details"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    agency = get_object_or_404(Agency, id=agency_id)

    areas = Area.objects.all()

    

    context = {

        'agency': agency,

        'areas': areas,

    }

    return render(request, 'custom_admin/agency_detail.html', context)





def admin_approve_agency(request, agency_id):

    """Approve an agency registration"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    agency = get_object_or_404(Agency, id=agency_id)

    

    # CONSTRAINT: Check if any of this agency's areas are already assigned to another APPROVED agency

    conflicting_agencies = Agency.objects.filter(

        status='APPROVED',

        assigned_areas__in=agency.assigned_areas.all()

    ).exclude(id=agency.id).distinct()

    

    if conflicting_agencies.exists():

        names = ", ".join([a.agency_name for a in conflicting_agencies])

        messages.error(request, f"Cannot approve agency. It shares areas with: {names}. Please resolve area assignments first.")

        return redirect('admin_agency_detail', agency_id=agency.id)

        

    agency.status = 'APPROVED'

    agency.approved_at = timezone.now()

    agency.approved_by = request.user

    agency.rejection_reason = ''

    agency.save()

    

    messages.success(request, f'Agency "{agency.agency_name}" has been approved.')

    return redirect('admin_agencies_list')





def admin_reject_agency(request, agency_id):

    """Reject an agency registration"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    agency = get_object_or_404(Agency, id=agency_id)

    

    if request.method == 'POST':

        reason = request.POST.get('reason', 'No reason provided')

        agency.status = 'REJECTED'

        agency.rejection_reason = reason

        agency.save()

        messages.warning(request, f'Agency "{agency.agency_name}" has been rejected.')

        return redirect('admin_agencies_list')

    

    return render(request, 'custom_admin/reject_agency.html', {'agency': agency})





def admin_assign_areas(request, agency_id):

    """Assign service areas to an agency"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    agency = get_object_or_404(Agency, id=agency_id)

    

    if request.method == 'POST':

        area_ids = request.POST.getlist('areas')

        

        # CONSTRAINT: If this agency is APPROVED, it cannot take areas owned by other APPROVED agencies

        if agency.status == 'APPROVED':

            conflicting_agencies = Agency.objects.filter(

                status='APPROVED',

                assigned_areas__id__in=area_ids

            ).exclude(id=agency.id).distinct()

            

            if conflicting_agencies.exists():

                names = ", ".join([a.agency_name for a in conflicting_agencies])

                messages.error(request, f"Cannot assign areas. Some areas are already assigned to active agencies: {names}")

                return redirect('admin_assign_areas', agency_id=agency_id)

        

        agency.assigned_areas.clear()

        for area_id in area_ids:

            area = Area.objects.get(id=area_id)

            agency.assigned_areas.add(area)

        agency.save()

        messages.success(request, f'Areas assigned to "{agency.agency_name}" successfully.')

        return redirect('admin_agency_detail', agency_id=agency_id)

    

    areas = Area.objects.all()

    context = {

        'agency': agency,

        'areas': areas,

    }

    return render(request, 'custom_admin/assign_areas.html', context)





# ===================== ADMIN AREA MANAGEMENT =====================



def admin_areas_list(request):

    """List all service areas"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    areas = Area.objects.all().order_by('city', 'name')

    context = {'areas': areas}

    return render(request, 'custom_admin/areas_list.html', context)





def admin_add_area(request):

    """Add a new service area"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    if request.method == 'POST':

        name = request.POST.get('name')

        city = request.POST.get('city')

        pincode = request.POST.get('pincode', '')

        description = request.POST.get('description', '')

        

        Area.objects.create(

            name=name,

            city=city,

            pincode=pincode,

            description=description

        )

        messages.success(request, f'Area "{name}" added successfully.')

        return redirect('admin_areas_list')

    

    return render(request, 'custom_admin/add_area.html')





def admin_delete_area(request, area_id):

    """Delete a service area"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    area = get_object_or_404(Area, id=area_id)

    area_name = area.name

    area.delete()

    messages.success(request, f'Area "{area_name}" deleted.')

    return redirect('admin_areas_list')





# ===================== ADMIN EXTENDED MANAGEMENT =====================



def admin_users_list(request):

    """List all registered users"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    users = CustomUser.objects.filter(role='USER').order_by('-date_joined')

    return render(request, 'custom_admin/users_list.html', {'users': users})





def admin_toggle_user_status(request, user_id):

    """Activate/Deactivate a user"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    user = get_object_or_404(CustomUser, id=user_id)

    if user.is_active:

        user.is_active = False

        messages.warning(request, f'User "{user.username}" deactivated.')

    else:

        user.is_active = True

        messages.success(request, f'User "{user.username}" activated.')

    user.save()

    return redirect('admin_users_list')





def admin_pickups_list(request):

    """List all pickup requests"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    status_filter = request.GET.get('status', 'all')

    pickups = PickupRequest.objects.all().order_by('-created_at')

    

    if status_filter != 'all':

        pickups = pickups.filter(status=status_filter.upper())

    

    return render(request, 'custom_admin/pickups_list.html', {

        'pickups': pickups,

        'status_filter': status_filter

    })





def admin_complaints_list(request):

    """List all complaints/reports"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    status_filter = request.GET.get('status', 'all')

    complaints = Complaint.objects.all().order_by('-created_at')

    

    if status_filter != 'all':

        complaints = complaints.filter(status=status_filter.upper())

    

    return render(request, 'custom_admin/complaints_list.html', {

        'complaints': complaints,

        'status_filter': status_filter

    })





def admin_resolve_complaint(request, complaint_id):

    """Resolve a complaint"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    complaint = get_object_or_404(Complaint, id=complaint_id)

    

    if request.method == 'POST':

        response = request.POST.get('response')

        status = request.POST.get('status')

        

        complaint.admin_response = response

        complaint.status = status

        complaint.save()

        

        messages.success(request, f'Complaint #{complaint.id} updated.')

        return redirect('admin_complaints_list')

        

    return render(request, 'custom_admin/complaint_detail.html', {'complaint': complaint})





def admin_payments_list(request):

    """List all paid pickups (Payment Reports)"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    payments = PickupRequest.objects.filter(payment_status='PAID').order_by('-updated_at')

    return render(request, 'custom_admin/payments.html', {'payments': payments})





def admin_performance(request):

    """Admin performance analytics"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    # System Stats

    active_agencies_count = Agency.objects.filter(status='APPROVED').count()

    completed_pickups = PickupRequest.objects.filter(status='COMPLETED')

    total_completed = completed_pickups.count()

    

    # Revenue (Need to sum amounts of PAID pickups)

    paid_pickups = PickupRequest.objects.filter(payment_status='PAID')

    total_revenue = sum(p.amount for p in paid_pickups if p.amount)

    

    # Agency Performance

    agencies = Agency.objects.all()

    agency_performance = []

    

    for agency in agencies:

        agency_pickups = PickupRequest.objects.filter(agency=agency)

        a_total = agency_pickups.count()

        a_completed = agency_pickups.filter(status='COMPLETED').count()

        a_pending = agency_pickups.filter(status__in=['PENDING', 'SCHEDULED', 'IN_PROGRESS']).count()

        

        a_paid = agency_pickups.filter(payment_status='PAID')

        a_revenue = sum(p.amount for p in a_paid if p.amount)

        

        agency_performance.append({

            'agency_name': agency.agency_name,

            'total_pickups': a_total,

            'completed_pickups': a_completed,

            'pending_pickups': a_pending,

            'revenue': a_revenue

        })

        

    # Analytics Data Preparation

    

    # 1. Agency Performance (Bar Chart)

    agency_labels = [ap['agency_name'] for ap in agency_performance]

    agency_completed = [ap['completed_pickups'] for ap in agency_performance]

    

    # 2. Status Overview (Pie Chart) -- Global stats

    status_counts = {}

    for choice in PickupRequest.STATUS_CHOICES:

        count = PickupRequest.objects.filter(status=choice[0]).count()

        if count > 0:

            status_counts[choice[1]] = count



    # 3. Monthly Activity (Trend) - Last 6 months -- Global stats

    today = date.today()

    monthly_data = {}

    for i in range(5, -1, -1):

        month_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1) # Approx

        month_label = month_start.strftime("%B")

        count = PickupRequest.objects.filter(created_at__month=month_start.month, created_at__year=month_start.year).count()

        monthly_data[month_label] = count



    context = {

        'total_revenue': total_revenue,

        'total_completed': total_completed,

        'active_agencies_count': active_agencies_count,

        'agency_performance': agency_performance,

        

        # Chart Data

        'agency_labels': agency_labels,

        'agency_completed': agency_completed,

        'status_labels': list(status_counts.keys()),

        'status_data': list(status_counts.values()),

        'monthly_labels': list(monthly_data.keys()),

        'monthly_data': list(monthly_data.values()),

    }

    return render(request, 'custom_admin/performance.html', context)





def admin_workers_list(request):

    """List all workers across agencies"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

    

    workers = Worker.objects.all().select_related('agency', 'assigned_area').order_by('-created_at')

    

    # Attach stats

    for worker in workers:

        worker.completed_count = PickupRequest.objects.filter(worker=worker, status='COMPLETED').count()

        worker.pending_count = PickupRequest.objects.filter(worker=worker, status__in=['SCHEDULED', 'IN_PROGRESS', 'ASSIGNED']).count()

        

    return render(request, 'custom_admin/workers.html', {'workers': workers})





# ===================== AGENCY DASHBOARD =====================



def agency_dashboard(request):

    """Agency dashboard view"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    try:

        agency = Agency.objects.get(user=request.user)

    except Agency.DoesNotExist:

        messages.error(request, 'Agency profile not found.')

        return redirect('login')

    

    assigned_areas = agency.assigned_areas.all()

    workers_count = Worker.objects.filter(agency=agency).count()

    pending_pickups = PickupRequest.objects.filter(agency=agency, status='PENDING').count()

    today = date.today()

    completed_today = PickupRequest.objects.filter(agency=agency, status='COMPLETED', completed_at__date=today).count()

    

    # Task Tracking (Daily Schedule)

    tasks_today = PickupRequest.objects.filter(agency=agency, scheduled_date=today)

    tasks_today_count = tasks_today.count()

    tasks_today_completed = tasks_today.filter(status='COMPLETED').count()

    

    recent_pickups = PickupRequest.objects.filter(agency=agency).order_by('-created_at')[:5]

    

    # Calculate total earnings

    paid_pickups = PickupRequest.objects.filter(agency=agency, payment_status='PAID')

    total_earnings = sum(p.amount for p in paid_pickups if p.amount)

    

    context = {

        'agency': agency,

        'assigned_areas': assigned_areas,

        'assigned_areas_count': assigned_areas.count(),

        'workers_count': workers_count,

        'pending_pickups': pending_pickups,

        'completed_today': completed_today,

        'tasks_today_count': tasks_today_count,

        'tasks_today_completed': tasks_today_completed,

        'recent_pickups': recent_pickups,

        'total_earnings': total_earnings,

    }

    return render(request, 'agency/dashboard.html', context)





def agency_areas(request):

    """View assigned service areas"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    areas = agency.assigned_areas.all()

    

    context = {

        'agency': agency,

        'areas': areas,

    }

    return render(request, 'agency/areas.html', context)





def agency_workers(request):

    """List all workers for the agency with performance record"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    workers = Worker.objects.filter(agency=agency).order_by('-created_at')

    

    # Attach performance stats

    for worker in workers:

        worker.completed_count = PickupRequest.objects.filter(worker=worker, status='COMPLETED').count()

        worker.pending_count = PickupRequest.objects.filter(worker=worker, status__in=['SCHEDULED', 'IN_PROGRESS', 'ASSIGNED']).count()

    

    context = {

        'agency': agency,

        'workers': workers,

    }

    return render(request, 'agency/workers.html', context)





def agency_add_worker(request):

    """Add a new worker"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    

    if request.method == 'POST':

        name = request.POST.get('name')

        phone = request.POST.get('phone')

        email = request.POST.get('email', '')

        address = request.POST.get('address', '')

        id_proof = request.POST.get('id_proof', '')

        assigned_area_id = request.POST.get('assigned_area')

        is_active = request.POST.get('is_active') == '1'

        

        worker = Worker.objects.create(

            agency=agency,

            name=name,

            phone=phone,

            email=email,

            address=address,

            id_proof=id_proof,

            is_active=is_active

        )

        

        if assigned_area_id:

            worker.assigned_area = Area.objects.get(id=assigned_area_id)

            worker.save()

        

        messages.success(request, f'Worker "{name}" added successfully.')

        return redirect('agency_workers')

    

    context = {

        'agency': agency,

        'areas': agency.assigned_areas.all(),

    }

    return render(request, 'agency/worker_form.html', context)





def agency_edit_worker(request, worker_id):

    """Edit a worker"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    worker = get_object_or_404(Worker, id=worker_id, agency=agency)

    

    if request.method == 'POST':

        worker.name = request.POST.get('name')

        worker.phone = request.POST.get('phone')

        worker.email = request.POST.get('email', '')

        worker.address = request.POST.get('address', '')

        worker.id_proof = request.POST.get('id_proof', '')

        worker.is_active = request.POST.get('is_active') == '1'

        

        assigned_area_id = request.POST.get('assigned_area')

        if assigned_area_id:

            worker.assigned_area = Area.objects.get(id=assigned_area_id)

        else:

            worker.assigned_area = None

        

        worker.save()

        messages.success(request, f'Worker "{worker.name}" updated successfully.')

        return redirect('agency_workers')

    

    context = {

        'agency': agency,

        'worker': worker,

        'areas': agency.assigned_areas.all(),

    }

    return render(request, 'agency/worker_form.html', context)





def agency_delete_worker(request, worker_id):

    """Delete a worker"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    worker = get_object_or_404(Worker, id=worker_id, agency=agency)

    worker_name = worker.name

    worker.delete()

    

    messages.success(request, f'Worker "{worker_name}" deleted.')

    return redirect('agency_workers')





def agency_pickups(request):

    """List pickup requests for the agency"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    status_filter = request.GET.get('status', 'all')

    

    if status_filter == 'all':

        pickups = PickupRequest.objects.filter(agency=agency).order_by('-created_at')

    else:

        pickups = PickupRequest.objects.filter(agency=agency, status=status_filter.upper()).order_by('-created_at')

    

    context = {

        'agency': agency,

        'pickups': pickups,

        'status_filter': status_filter,

    }

    return render(request, 'agency/pickups.html', context)





def agency_pickup_detail(request, pickup_id):

    """View pickup request details"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    pickup = get_object_or_404(PickupRequest, id=pickup_id, agency=agency)

    

    context = {

        'agency': agency,

        'pickup': pickup,

    }

    return render(request, 'agency/pickup_detail.html', context)





def agency_update_pickup(request, pickup_id):

    """Update pickup status and schedule"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    pickup = get_object_or_404(PickupRequest, id=pickup_id, agency=agency)

    

    if request.method == 'POST':

        # Capture original state for notifications

        original_status = pickup.status

        original_amount = pickup.amount

        

        pickup.status = request.POST.get('status')

        pickup.notes = request.POST.get('notes', '')

        

        worker_id = request.POST.get('worker')

        if worker_id:

            pickup.worker = Worker.objects.get(id=worker_id)

        

        scheduled_date = request.POST.get('scheduled_date')

        scheduled_time = request.POST.get('scheduled_time')

        

        if scheduled_date:

            pickup.scheduled_date = scheduled_date

        if scheduled_time:

            pickup.scheduled_time = scheduled_time

            

        amount = request.POST.get('amount')

        if amount:

            pickup.amount = amount

            

        payment_status = request.POST.get('payment_status')

        if payment_status:

            pickup.payment_status = payment_status

        

        # Validation for COMPLETED status

        if pickup.status == 'COMPLETED':

            # Check date

            check_date = pickup.scheduled_date

            if isinstance(check_date, str):

                from datetime import datetime

                try:

                    check_date = datetime.strptime(check_date, '%Y-%m-%d').date()

                except ValueError:

                    pass # Should not happen with date input

            

            # Check date and time

            now = timezone.localtime(timezone.now())

            if check_date and check_date > now.date():

                messages.error(request, 'Cannot mark as Completed. Scheduled date is in the future.')

                return redirect('agency_update_pickup', pickup_id=pickup.id)

            elif check_date and check_date == now.date():

                # Check time if date is today

                check_time = pickup.scheduled_time

                if isinstance(check_time, str):

                   from datetime import datetime

                   try:

                       check_time = datetime.strptime(check_time, '%H:%M').time()

                   except ValueError:

                       pass

                

                if check_time and check_time > now.time():

                    messages.error(request, 'Cannot mark as Completed. Scheduled time is in the future.')

                    return redirect('agency_update_pickup', pickup_id=pickup.id)



            # Check payment

            if pickup.payment_status != 'PAID':

                messages.error(request, 'Cannot mark as Completed. Payment must be Verified/Paid first.')

                return redirect('agency_update_pickup', pickup_id=pickup.id)



        if pickup.status == 'COMPLETED':

            pickup.completed_at = timezone.now()

        

        pickup.save()

        

        # Check for notifications

        if original_status != pickup.status:

            if pickup.status == 'SCHEDULED':

                msg = f"Your pickup request #{pickup.id} has been scheduled."

                if pickup.scheduled_date:

                    msg += f" Date: {pickup.scheduled_date}"

                if pickup.scheduled_time:

                    msg += f" Time: {pickup.scheduled_time}"

                create_notification(pickup.user, msg, 'SCHEDULED', pickup)

            elif pickup.status == 'COMPLETED':

                msg = f"Your pickup request #{pickup.id} has been completed."

                create_notification(pickup.user, msg, 'COMPLETED', pickup)

                

        # Payment notification (if amount changed or set)

        if pickup.amount and pickup.payment_status == 'PENDING':

            # Check if amount is new or changed

            if str(original_amount) != str(pickup.amount):

                msg = f"Payment of {pickup.amount} is pending for request #{pickup.id}."

                create_notification(pickup.user, msg, 'PAYMENT', pickup)



        messages.success(request, f'Pickup #{pickup.id} updated successfully.')

        return redirect('agency_pickup_detail', pickup_id=pickup.id)

    

    workers = Worker.objects.filter(agency=agency, is_active=True)

    

    # Check if pickup is in the future (for masking completion option)

    is_future_pickup = False

    if pickup.scheduled_date:

        now = timezone.localtime(timezone.now())

        if pickup.scheduled_date > now.date():

            is_future_pickup = True

        elif pickup.scheduled_date == now.date() and pickup.scheduled_time and pickup.scheduled_time > now.time():

             is_future_pickup = True

    

    context = {

        'agency': agency,

        'pickup': pickup,

        'workers': workers,

        'is_future_pickup': is_future_pickup,

    }

    return render(request, 'agency/pickup_update.html', context)





def agency_schedule(request):

    """View scheduled pickups"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    scheduled_pickups = PickupRequest.objects.filter(

        agency=agency,

        status__in=['SCHEDULED', 'IN_PROGRESS'],

        scheduled_date__isnull=False

    ).order_by('scheduled_date', 'scheduled_time')

    

    context = {

        'agency': agency,

        'scheduled_pickups': scheduled_pickups,

    }

    context = {

        'agency': agency,

        'scheduled_pickups': scheduled_pickups,

    }

    return render(request, 'agency/schedule.html', context)





def agency_analytics(request):

    """View agency analytics"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    assigned_areas = agency.assigned_areas.all()

    

    analytics_data = []

    

    for area in assigned_areas:

        # Get all pickups for this agency in this area

        area_pickups = PickupRequest.objects.filter(agency=agency, area=area)

        

        # Area totals

        total_pickups = area_pickups.count()

        completed_count = area_pickups.filter(status='COMPLETED').count()

        pending_count = area_pickups.filter(status='PENDING').count()

        

        # Calculate revenue (python sum to avoid import issues)

        paid_pickups = area_pickups.filter(payment_status='PAID')

        total_revenue = sum(p.amount for p in paid_pickups if p.amount)

        

        # Worker stats for this area

        worker_stats = []

        # Get workers who have assigned items in this area OR just check all agency workers

        # Checking all agency workers is safer to catch everyone

        for worker in agency.workers.all():

            worker_area_pickups = area_pickups.filter(worker=worker)

            if worker_area_pickups.exists():

                w_total = worker_area_pickups.count()

                w_completed = worker_area_pickups.filter(status='COMPLETED').count()

                w_pending = worker_area_pickups.filter(status='PENDING').count()

                

                worker_stats.append({

                    'name': worker.name,

                    'total': w_total,

                    'completed': w_completed,

                    'pending': w_pending

                })

        

        analytics_data.append({

            'area': area,

            'total_pickups': total_pickups,

            'completed_count': completed_count,

            'pending_count': pending_count,

            'total_revenue': total_revenue,

            'worker_stats': worker_stats

        })

        

    context = {

        'agency': agency,

        'analytics_data': analytics_data,

    }

    return render(request, 'agency/analytics.html', context)





def agency_payments(request):

    """View payment details"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

    

    agency = get_object_or_404(Agency, user=request.user)

    payments = PickupRequest.objects.filter(agency=agency, payment_status='PAID').order_by('-updated_at')

    

    context = {

        'agency': agency,

        'payments': payments,

    }

    return render(request, 'agency/payments.html', context)





# ===================== USER DASHBOARD =====================



def user_dashboard(request):

    """User dashboard view"""

    if not request.user.is_authenticated or request.user.role != 'USER':

        return redirect('login')

    

    # User stats

    requests = PickupRequest.objects.filter(user=request.user)

    pending_requests = requests.filter(status='PENDING').count()

    scheduled_requests = requests.filter(status='SCHEDULED').count()

    completed_requests = requests.filter(status='COMPLETED').count()

    

    recent_requests = requests.order_by('-created_at')[:5]

    

    # Notifications

    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')

    

    context = {

        'notifications': notifications,

        'pending_requests': pending_requests,

        'scheduled_requests': scheduled_requests,

        'completed_requests': completed_requests,

        'recent_requests': recent_requests,

    }

    return render(request, 'user_panel/dashboard.html', context)





def user_request_pickup(request):

    """Create a new pickup request"""

    if not request.user.is_authenticated or request.user.role != 'USER':

        return redirect('login')

    

    if request.method == 'POST':

        area_id = request.POST.get('area')

        waste_type = request.POST.get('waste_type')

        address = request.POST.get('address')

        description = request.POST.get('description', '')

        

        try:

            area = Area.objects.get(id=area_id)

            



            

            # ROUTING LOGIC: Find agency assigned to this area

            # Constraint ensures only one APPROVED agency handles an area

            assigned_agency = Agency.objects.filter(

                assigned_areas=area, 

                status='APPROVED'

            ).first()

            

            # Create request

            pickup = PickupRequest.objects.create(

                user=request.user,

                area=area,

                agency=assigned_agency,  # Auto-assigned

                waste_type=waste_type,

                address=address,

                description=description,

                status='PENDING'

            )

            

            if assigned_agency:

                messages.success(request, f'Pickup request submitted! Assigned to {assigned_agency.agency_name}.')

            else:

                messages.warning(request, 'Pickup request submitted. Pending agency routing (Admin will review).')

                

            return redirect('user_my_requests')

            

        except Area.DoesNotExist:

            messages.error(request, 'Selected area invalid.')

            

    areas = Area.objects.all().order_by('name')

    return render(request, 'user_panel/request_pickup.html', {'areas': areas})





def user_my_requests(request):

    """View user's pickup requests"""

    if not request.user.is_authenticated or request.user.role != 'USER':

        return redirect('login')

    

    status_filter = request.GET.get('status', 'all')

    requests = PickupRequest.objects.filter(user=request.user).order_by('-created_at')

    

    if status_filter != 'all':

        requests = requests.filter(status=status_filter.upper())

    

    return render(request, 'user_panel/my_requests.html', {'requests': requests})





def user_pay_pickup(request, pickup_id):

    """Dummy payment page for user"""

    if not request.user.is_authenticated or request.user.role != 'USER':

        return redirect('login')

        

    pickup = get_object_or_404(PickupRequest, id=pickup_id, user=request.user)

    

    if request.method == 'POST':

        # Simulate payment processing

        pickup.payment_status = 'PAID'

        pickup.save()

        

        # Remove "Payment Pending" notifications for this pickup

        Notification.objects.filter(

            user=request.user, 

            related_pickup=pickup, 

            notification_type='PAYMENT'

        ).delete()

        

        messages.success(request, f'Payment of ₹{pickup.amount} successful! Receipt #TXN{timezone.now().timestamp()}')

        return redirect('user_my_requests')

        

    return render(request, 'user_panel/pay_pickup.html', {'pickup': pickup})





def mark_notification_read(request, notification_id):

    """Mark notification as read"""

    if not request.user.is_authenticated:

        return redirect('login')

        

    notification = get_object_or_404(Notification, id=notification_id, user=request.user)

    notification.is_read = True

    notification.save()

    

    # Redirect back to where they came from

    return redirect(request.META.get('HTTP_REFERER', 'user_dashboard'))





# ===================== FEEDBACK MANAGEMENT =====================



def user_submit_feedback(request, pickup_id):

    """User submit feedback for a completed pickup"""

    if not request.user.is_authenticated or request.user.role != 'USER':

        return redirect('login')

        

    pickup = get_object_or_404(PickupRequest, id=pickup_id, user=request.user)

    

    if pickup.status != 'COMPLETED':

        messages.error(request, 'Feedback can only be submitted for completed pickups.')

        return redirect('user_my_requests')

        

    if hasattr(pickup, 'feedback'):

        messages.info(request, 'You have already submitted feedback for this pickup.')

        return redirect('user_my_requests')

        

    if request.method == 'POST':

        rating = request.POST.get('rating')

        comment = request.POST.get('comment', '')

        

        Feedback.objects.create(

            pickup=pickup,

            rating=rating,

            comment=comment

        )

        

        # Notify Agency (Optional: could create a notification for agency user if we had that system)

            

        messages.success(request, 'Thank you for your feedback!')

        return redirect('user_my_requests')

        

    return render(request, 'user_panel/submit_feedback.html', {'pickup': pickup})





    return render(request, 'user_panel/submit_feedback.html', {'pickup': pickup})





def user_reviews(request):

    """User review history"""

    if not request.user.is_authenticated or request.user.role != 'USER':

        return redirect('login')

        

    reviews = Feedback.objects.filter(pickup__user=request.user).order_by('-created_at')

    return render(request, 'user_panel/review_history.html', {'reviews': reviews})





def agency_feedback_list(request):

    """Agency view feedback"""

    if not request.user.is_authenticated or request.user.role != 'AGENCY':

        return redirect('login')

        

    agency = get_object_or_404(Agency, user=request.user)

    

    # Get all pickups for this agency that have feedback

    feedbacks = Feedback.objects.filter(pickup__agency=agency).order_by('-created_at')

    

    return render(request, 'agency/feedback_list.html', {'agency': agency, 'feedbacks': feedbacks})





def admin_feedback_list(request):

    """Admin view all feedback"""

    if not request.user.is_authenticated or request.user.role != 'ADMIN':

        return redirect('login')

        

    feedbacks = Feedback.objects.all().order_by('-created_at')

    

    return render(request, 'custom_admin/feedback_list.html', {'feedbacks': feedbacks})





def user_analytics(request):

    """User analytics dashboard"""

    if not request.user.is_authenticated or request.user.role != 'USER':

        return redirect('login')



    # 1. Waste Type Distribution

    pickups = PickupRequest.objects.filter(user=request.user)

    waste_counts = {}

    for choice in PickupRequest.WASTE_TYPE_CHOICES:

        count = pickups.filter(waste_type=choice[0]).count()

        if count > 0:

            waste_counts[choice[1]] = count

            

    # 2. Pickup Status Overview

    status_counts = {}

    for choice in PickupRequest.STATUS_CHOICES:

        count = pickups.filter(status=choice[0]).count()

        if count > 0:

            status_counts[choice[1]] = count



    # 3. Monthly Activity (Trend) - Last 6 months

    today = date.today()

    monthly_data = {}

    for i in range(5, -1, -1):

        month_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1) # Approx

        month_label = month_start.strftime("%B")

        count = pickups.filter(created_at__month=month_start.month, created_at__year=month_start.year).count()

        monthly_data[month_label] = count



    context = {

        'waste_labels': list(waste_counts.keys()),

        'waste_data': list(waste_counts.values()),

        'status_labels': list(status_counts.keys()),

        'status_data': list(status_counts.values()),

        'monthly_labels': list(monthly_data.keys()),

        'monthly_data': list(monthly_data.values()),

        'total_pickups': pickups.count(),

        'completed_pickups_count': pickups.filter(status='COMPLETED').count(),

        'pending_pickups_count': pickups.filter(status='PENDING').count(),

    }

    

    return render(request, 'user_panel/analytics.html', context)





def user_profile(request):
    """User profile management"""
    if not request.user.is_authenticated:
        return redirect('login')
        
    user = request.user
    
    if request.method == 'POST':
        user.email = request.POST.get('email')
        user.full_name = request.POST.get('full_name')
        user.phone = request.POST.get('phone')
        user.address = request.POST.get('address')
        
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password:
            if new_password == confirm_password:
                user.set_password(new_password)
                user.plain_password = new_password  # Keep consistent with register logic
                
                user.save()
                
                # Maintain session after password change
                from django.contrib.auth import update_session_auth_hash
                update_session_auth_hash(request, user)
                
                messages.success(request, 'Profile and password updated successfully.')
            else:
                messages.error(request, 'Passwords do not match.')
                return render(request, 'user_panel/profile.html', {'user': user})
        else:
            user.save()
            messages.success(request, 'Profile updated successfully.')
            
        return redirect('user_profile')

    return render(request, 'user_panel/profile.html', {'user': user})


# ----------------------------------------------------------------------
# Agency Complaint Management
# ----------------------------------------------------------------------

def agency_complaints_list(request):
    """List complaints assigned to the agency"""
    if not request.user.is_authenticated or request.user.role != 'AGENCY':
        return redirect('login')
    
    agency = get_object_or_404(Agency, user=request.user)
    status_filter = request.GET.get('status', 'all')
    
    complaints = Complaint.objects.filter(agency=agency).order_by('-created_at')
    
    if status_filter != 'all':
        complaints = complaints.filter(status=status_filter.upper())
    
    context = {
        'agency': agency,
        'complaints': complaints,
        'status_filter': status_filter
    }
    return render(request, 'agency/complaints_list.html', context)


def agency_resolve_complaint(request, complaint_id):
    """Agency takes action on a complaint"""
    if not request.user.is_authenticated or request.user.role != 'AGENCY':
        return redirect('login')
    
    agency = get_object_or_404(Agency, user=request.user)
    complaint = get_object_or_404(Complaint, id=complaint_id, agency=agency)
    
    if request.method == 'POST':
        response = request.POST.get('response')
        status = request.POST.get('status')
        
        if response:
            complaint.agency_response = response
        if status:
            complaint.status = status
            
        complaint.save()
        messages.success(request, f'Complaint #{complaint.id} updated successfully.')
        return redirect('agency_complaints_list')
    
    context = {
        'agency': agency,
        'complaint': complaint
    }
    return render(request, 'agency/complaint_action.html', context)


# ----------------------------------------------------------------------
# User Complaint Management
# ----------------------------------------------------------------------

def user_complaints_list(request):
    """List user's complaints"""
    if not request.user.is_authenticated or request.user.role != 'USER':
        return redirect('login')
    
    complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
    
    return render(request, 'user_panel/complaints_list.html', {'complaints': complaints})


def user_submit_complaint(request):
    """User submits a new complaint"""
    if not request.user.is_authenticated or request.user.role != 'USER':
        return redirect('login')
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        description = request.POST.get('description')
        agency_id = request.POST.get('agency')
        
        complaint = Complaint(
            user=request.user,
            subject=subject,
            description=description,
            status='PENDING'
        )
        
        if agency_id:
            try:
                complaint.agency = Agency.objects.get(id=agency_id)
            except Agency.DoesNotExist:
                pass
        
        complaint.save()
        messages.success(request, 'Complaint submitted successfully.')
        return redirect('user_complaints_list')
    
    agencies = Agency.objects.filter(status='APPROVED')
    return render(request, 'user_panel/submit_complaint.html', {'agencies': agencies})
