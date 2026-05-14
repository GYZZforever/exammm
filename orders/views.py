from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from accounts.roles import get_user_role
from .forms import OrderForm
from .models import Order


def _orders_role_or_redirect(request):
    role = get_user_role(request.user)
    if role not in ('client', 'manager', 'admin'):
        messages.error(request, 'Доступ к заказам только у ролей клиент, менеджер или администратор.')
        return None, redirect('products:product_list')
    return role, None


def _order_queryset_for_role(user, role):
    qs = Order.objects.select_related('user', 'product', 'product__category')
    if role == 'client':
        return qs.filter(user=user)
    return qs


def _can_edit_order(user, role, order):
    if role in ('manager', 'admin'):
        return True
    if role == 'client':
        return order.user_id == user.id and order.status == Order.STATUS_NEW
    return False


def _can_delete_order(user, role, order):
    if role in ('manager', 'admin'):
        return True
    if role == 'client':
        return order.user_id == user.id and order.status == Order.STATUS_NEW
    return False


@login_required
def order_list(request):
    role, redir = _orders_role_or_redirect(request)
    if redir:
        return redir

    qs = _order_queryset_for_role(request.user, role)
    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'orders/order_list.html',
        {'page_obj': page_obj, 'user_role': role},
    )


@login_required
def order_create(request):
    role, redir = _orders_role_or_redirect(request)
    if redir:
        return redir

    if request.method == 'POST':
        form = OrderForm(request.POST, role=role)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            messages.success(request, 'Заказ создан.')
            return redirect('orders:order_list')
    else:
        form = OrderForm(role=role)

    return render(
        request,
        'orders/order_form.html',
        {'form': form, 'title': 'Новый заказ', 'user_role': role},
    )


@login_required
def order_update(request, pk):
    role, redir = _orders_role_or_redirect(request)
    if redir:
        return redir

    qs = _order_queryset_for_role(request.user, role)
    order = get_object_or_404(qs, pk=pk)

    if not _can_edit_order(request.user, role, order):
        return HttpResponseForbidden('Нельзя редактировать этот заказ.')

    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order, role=role)
        if form.is_valid():
            form.save()
            messages.success(request, 'Заказ сохранён.')
            return redirect('orders:order_list')
    else:
        form = OrderForm(instance=order, role=role)

    return render(
        request,
        'orders/order_form.html',
        {'form': form, 'title': f'Заказ #{order.pk}', 'order': order, 'user_role': role},
    )


@login_required
def order_delete(request, pk):
    role, redir = _orders_role_or_redirect(request)
    if redir:
        return redir

    qs = _order_queryset_for_role(request.user, role)
    order = get_object_or_404(qs, pk=pk)

    if not _can_delete_order(request.user, role, order):
        return HttpResponseForbidden('Нельзя удалить этот заказ.')

    if request.method == 'POST':
        order.delete()
        messages.success(request, 'Заказ удалён.')
        return redirect('orders:order_list')

    return render(
        request,
        'orders/order_confirm_delete.html',
        {'order': order, 'user_role': role},
    )
