from django.shortcuts import render
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from blog.models import Notification
from .models import Ticket
from .forms import TicketResponseForm


def is_support(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_support)
def ticket_list(request):
    tickets = Ticket.objects.all().order_by('-created_at')
    return render(request, 'support/ticket_list.html', {'tickets': tickets})


@login_required
@user_passes_test(is_support)
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if request.method == 'POST':
        form = TicketResponseForm(request.POST, instance=ticket)
        if form.is_valid():
            response_ticket = form.save(commit=False)
            response_ticket.support_agent = request.user
            response_ticket.save()

            signal = ticket.signalement 
            Notification.objects.create(
                user=signal.user,             
                post=signal.post,             
                message=f"Votre signalement a été {ticket.status} : {ticket.response}",
                is_read=False
            )

            return redirect('ticket_list')
    else:
        form = TicketResponseForm(instance=ticket)
    
    return render(request, 'support/ticket_detail.html', {'ticket': ticket, 'form': form})

