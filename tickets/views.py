from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.contrib.auth.models import User
from .models import Ticket
from .forms import TicketForm, AdminTicketForm


def is_admin(user):
    return user.is_staff


@login_required
def create_ticket(request):
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.status = 'Open'  # Set default status to Open
            ticket.save()
            
            # Send email to user who created the ticket
            user_html_message = render_to_string('emails/ticket_created_user.html', {
                'ticket': ticket,
                'site_url': request.build_absolute_uri('/').rstrip('/')
            })
            send_mail(
                'Ticket Created Successfully',
                f'Your ticket "{ticket.title}" has been created successfully. We will get back to you soon.',
                None,
                [ticket.user.email],
                html_message=user_html_message,
                fail_silently=True,
            )
            
            # Send email to all admins about the new ticket
            admin_users = User.objects.filter(is_staff=True)
            admin_emails = [admin.email for admin in admin_users if admin.email]
            
            if admin_emails:
                admin_html_message = render_to_string('emails/ticket_created_admin.html', {
                    'ticket': ticket,
                    'site_url': request.build_absolute_uri('/').rstrip('/')
                })
                
                send_mail(
                    f'New Ticket Created: {ticket.title}',
                    f'A new ticket has been created by {ticket.user.username}.',
                    None,
                    admin_emails,
                    html_message=admin_html_message,
                    fail_silently=True,
                )
            
            return redirect('tickets:user_tickets')
    else:
        form = TicketForm()
    return render(request, 'tickets/create_ticket.html', {'form': form})


@login_required
def user_tickets(request):
    status_filter = request.GET.get('status', 'all')
    
    if status_filter == 'all':
        tickets = Ticket.objects.filter(user=request.user)
    elif status_filter == 'open':
        tickets = Ticket.objects.filter(user=request.user, status='Open')
    elif status_filter == 'in_progress':
        tickets = Ticket.objects.filter(user=request.user, status='In Progress')
    elif status_filter == 'resolved':
        tickets = Ticket.objects.filter(user=request.user, status='Resolved')
    elif status_filter == 'closed':
        tickets = Ticket.objects.filter(user=request.user, status='Closed')
    else:
        tickets = Ticket.objects.filter(user=request.user)
    
    return render(request, 'tickets/user_tickets.html', {
        'tickets': tickets,
        'current_status': status_filter
    })


@login_required
@user_passes_test(is_admin)
def all_tickets(request):
    status_filter = request.GET.get('status', 'all')
    
    if status_filter == 'all':
        tickets = Ticket.objects.all()
    elif status_filter == 'open':
        tickets = Ticket.objects.filter(status='Open')
    elif status_filter == 'in_progress':
        tickets = Ticket.objects.filter(status='In Progress')
    elif status_filter == 'resolved':
        tickets = Ticket.objects.filter(status='Resolved')
    elif status_filter == 'closed':
        tickets = Ticket.objects.filter(status='Closed')
    else:
        tickets = Ticket.objects.all()
    
    return render(request, 'tickets/all_tickets.html', {
        'tickets': tickets,
        'current_status': status_filter
    })


@login_required
@user_passes_test(is_admin)
def update_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    # Check if ticket is resolved or closed
    if ticket.status in ['Resolved', 'Closed']:
        return render(request, 'tickets/update_ticket.html', {
            'form': None,
            'ticket': ticket,
            'readonly': True
        })
    
    if request.method == 'POST':
        form = AdminTicketForm(request.POST, instance=ticket)
        if form.is_valid():
            ticket = form.save()
            
            # Prepare email content
            email_subject = f'Your ticket "{ticket.title}" has been updated'
            html_message = render_to_string('emails/ticket_updated.html', {
                'ticket': ticket,
                'site_url': request.build_absolute_uri('/').rstrip('/')
            })
            
            send_mail(
                email_subject,
                f'Your ticket "{ticket.title}" status is now {ticket.status}.',
                None,
                [ticket.user.email],
                html_message=html_message,
                fail_silently=True,
            )
            return redirect('tickets:all_tickets')
    else:
        form = AdminTicketForm(instance=ticket)
    return render(request, 'tickets/update_ticket.html', {'form': form, 'ticket': ticket, 'readonly': False})


@login_required
@user_passes_test(is_admin)
def close_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    ticket.status = 'Closed'
    ticket.save()
    send_mail(
        'Ticket Closed',
        f'Your ticket "{ticket.title}" has been closed.',
        None,
        [ticket.user.email],
        fail_silently=True,
    )
    return redirect('tickets:all_tickets')
