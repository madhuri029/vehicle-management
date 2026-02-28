from django.shortcuts import render
from django.db.models import Sum
from django.http import HttpResponse
import csv

from .models import Shipment


def reports_dashboard(request):
    shipments = Shipment.objects.all()

    # Shipment Counts
    total_shipments = shipments.count()
    delivered = shipments.filter(status='DELIVERED').count()
    cancelled = shipments.filter(status='CANCELLED').count()
    rto = shipments.filter(status='RTO').count()

    # Revenue (Only Delivered)
    total_revenue = shipments.filter(
        status='DELIVERED'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Payment Breakdown (Delivered Only)
    cash_payments = shipments.filter(
        status='DELIVERED',
        payment_type='CASH'
    ).aggregate(total=Sum('amount'))['total'] or 0

    online_payments = shipments.filter(
        status='DELIVERED',
        payment_type='ONLINE'
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Refund Amount (Cancelled + RTO)
    refund_amount = shipments.filter(
        status__in=['CANCELLED', 'RTO']
    ).aggregate(total=Sum('refund_amount'))['total'] or 0

    # Driver Performance (Dynamic from DB)
    driver_data = []
    drivers = shipments.values('driver__name').distinct()

    for driver in drivers:
        driver_name = driver['driver__name']
        driver_shipments = shipments.filter(driver__name=driver_name)

        completed = driver_shipments.filter(status='DELIVERED').count()
        attempts = driver_shipments.count()

        success_rate = 0
        if attempts > 0:
            success_rate = round((completed / attempts) * 100, 2)

        earnings = driver_shipments.filter(
            status='DELIVERED'
        ).aggregate(total=Sum('amount'))['total'] or 0

        driver_data.append({
            "name": driver_name,
            "completed": completed,
            "success_rate": success_rate,
            "earnings": earnings,
            "attempts": attempts,
        })

    context = {
        "total_shipments": total_shipments,
        "delivered": delivered,
        "cancelled": cancelled,
        "rto": rto,
        "total_revenue": total_revenue,
        "cash_payments": cash_payments,
        "online_payments": online_payments,
        "refund_amount": refund_amount,
        "driver_data": driver_data,
    }

    return render(request, "reports/dashboard.html", context)


def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="shipment_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Tracking ID',
        'Status',
        'Amount',
        'Refund Amount',
        'Payment Type',
        'Driver',
        'Created At'
    ])

    shipments = Shipment.objects.all()

    for shipment in shipments:
        writer.writerow([
            shipment.tracking_id,
            shipment.status,
            shipment.amount,
            shipment.refund_amount,
            shipment.payment_type,
            shipment.driver.name,
            shipment.created_at
        ])

    return response