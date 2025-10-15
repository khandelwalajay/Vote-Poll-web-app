from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .forms import CreatePollForm
from .models import Poll

def home(request):
    polls = Poll.objects.all()
    return render(request, 'poll/home.html', {'polls': polls})

def create(request):
    if request.method == 'POST':
        form = CreatePollForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = CreatePollForm()
    return render(request, 'poll/create.html', {'form': form})

def vote(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id)

    if request.method == 'POST':
        selected_option = request.POST.get('poll')

        if selected_option == 'option1':
            poll.option_one_count += 1
        elif selected_option == 'option2':
            poll.option_two_count += 1
        elif selected_option == 'option3':
            poll.option_three_count += 1
        else:
            return HttpResponse('Invalid form option', status=400)

        poll.save()
        return redirect('results', poll_id=poll.id)

    return render(request, 'poll/vote.html', {'poll': poll})

def results(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id)
    return render(request, 'poll/results.html', {'poll': poll})
