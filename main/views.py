from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from .models import Article, Category, Tag, Comment, Contex, NewsLetter, Contact


def article_list_view(request):
    articles = Article.objects.filter(published=True).order_by('-created_at')
    categories = Category.objects.all()
    tags = Tag.objects.all()

    search_query = request.GET.get('q')
    if search_query:
        articles = articles.filter(
            Q(title__icontains=search_query) | Q(intro__icontains=search_query)
        )

    category_id = request.GET.get('category')
    if category_id:
        articles = articles.filter(categories__id=category_id)

    tag_id = request.GET.get('tag')
    if tag_id:
        articles = articles.filter(tags__id=tag_id)

    context = {
        'articles': articles,
        'categories': categories,
        'tags': tags,
    }
    return render(request, 'index.html', context)


def article_detail_view(request, pk):
    article = get_object_or_404(Article, pk=pk, published=True)

    article.views += 1
    article.save(update_fields=['views'])

    contexts = Contex.objects.filter(article_id=article)

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        message = request.POST.get('message')

        if full_name and email and message:
            comment = Comment.objects.create(
                full_name=full_name,
                email=email,
                message=message,
                published=True
            )
            article.comments = comment
            article.save(update_fields=['comments'])
            messages.success(request, "Izohingiz qabul qilindi!")
            return redirect('article_detail', pk=article.pk)

    context = {
        'article': article,
        'contexts': contexts,
        'categories': Category.objects.all(),
        'tags': Tag.objects.all(),
    }
    return render(request, 'detail-page.html', context)


def newsletter_subscribe_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        if email:
            if not NewsLetter.objects.filter(email=email).exists():
                NewsLetter.objects.create(email=email)
                messages.success(request, "Muvaffaqiyatli obuna bo'ldingiz!")
            else:
                messages.info(request, "Siz allaqachon obuna bo'lgansiz.")

    return redirect(request.META.get('HTTP_REFERER', 'article_list'))


def contact_view(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number', '')
        subject = request.POST.get('subject', '')
        text = request.POST.get('text')

        if full_name and email and text:
            Contact.objects.create(
                full_name=full_name,
                email=email,
                phone_number=phone_number,
                subject=subject,
                text=text
            )
            messages.success(request, "Xabaringiz yuborildi!")
            return redirect('contact')

    return render(request, 'contact.html')