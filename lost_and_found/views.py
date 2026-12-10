from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Count, Q, Avg
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Listing, Location, AnimalSpecies, Favorite

def listing_list(request):
    listings = Listing.published.all()
    return render(request, 'lost_and_found/listing/list.html', {'listings': listings})

def listing_detail(request, id):
    listing = get_object_or_404(Listing.published, id=id)
    return render(request, 'lost_and_found/listing/detail.html', {'listing': listing})

@login_required
def toggle_favorite(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, listing=listing)
    
    if not created:
        favorite.delete()
        messages.success(request, "Объявление удалено из избранного.")
    else:
        messages.success(request, "Объявление добавлено в избранное.")
        
    return redirect('lost_and_found:listing_detail', id=listing.id)

@login_required
def profile(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('listing', 'listing__animal', 'listing__location').order_by('-added_at')
    return render(request, 'lost_and_found/profile.html', {'favorites': favorites})

def statistics(request):
    total_listings = Listing.objects.count()
    active_listings = Listing.objects.filter(status='AC').count()
    lost_listings = Listing.objects.filter(listing_type='LOST').count()
    
    by_species = (
        AnimalSpecies.objects
        .annotate(total=Count('animalbreed__animal__listings'))
        .filter(total__gt=0)
        .order_by('-total')
    )
    
    context = {
        'total_listings': total_listings,
        'active_listings': active_listings,
        'lost_listings': lost_listings,
        'labels': [s.species_name for s in by_species],
        'data': [s.total for s in by_species],
    }
    return render(request, 'lost_and_found/statistics.html', context)

def home(request):
    counters = Listing.objects.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(status='AC')),
        lost=Count('id', filter=Q(listing_type='LOST'))
    )

    latest_listings = (
        Listing.objects
        .filter(status='AC')
        .exclude(animal__species__species_name='')
        .select_related('animal', 'animal__species', 'location', 'user')
        .order_by('-created_at')[:6]
    )

    top_cities = (
        Location.objects
        .annotate(total=Count('listing'))
        .filter(total__gt=0)
        .order_by('-total')[:5]
    )

    avg_images = Listing.objects.annotate(img_count=Count('images')).aggregate(avg=Avg('img_count'))

    context = {
        'counters': counters,
        'latest_listings': latest_listings,
        'top_cities': top_cities,
        'avg_images': avg_images,
        'is_superuser': request.user.is_authenticated and request.user.is_superuser,
    }
    return render(request, 'lost_and_found/home.html', context)

# создание объявления
class ListingCreateView(CreateView):
    model = Listing
    template_name = 'lost_and_found/listing/listing_form.html'
    fields = ['listing_type', 'animal', 'location', 'description', 'event_date', 'status']
    success_url = reverse_lazy('lost_and_found:listing_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

# редактирование
class ListingUpdateView(UpdateView):
    model = Listing
    template_name = 'lost_and_found/listing/listing_form.html'
    fields = ['listing_type', 'animal', 'location', 'description', 'event_date', 'status']
    success_url = reverse_lazy('lost_and_found:listing_list')

# удаление
class ListingDeleteView(DeleteView):
    model = Listing
    template_name = 'lost_and_found/listing/listing_confirm_delete.html'
    success_url = reverse_lazy('lost_and_found:listing_list')