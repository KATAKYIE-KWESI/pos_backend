from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from io import BytesIO


def generate_receipt_pdf(sale):
    buffer = BytesIO()
    # A5 is large for a receipt, but we'll use a clean center-column layout
    doc = SimpleDocTemplate(
        buffer, pagesize=A5,
        rightMargin=15 * mm, leftMargin=15 * mm,
        topMargin=10 * mm, bottomMargin=10 * mm,
    )

    styles = getSampleStyleSheet()

    # Custom Modern Styles
    brand_style = ParagraphStyle(
        "Brand", parent=styles["Normal"],
        alignment=1, fontName="Helvetica-Bold", fontSize=16,
        textColor=colors.HexColor("#0f172a"), spaceAfter=2 * mm
    )
    header_style = ParagraphStyle(
        "Header", parent=styles["Normal"],
        alignment=1, fontSize=8, textColor=colors.HexColor("#64748b"),
        leading=10
    )
    label_style = ParagraphStyle(
        "Label", parent=styles["Normal"],
        fontSize=8, fontName="Helvetica-Bold", textColor=colors.HexColor("#1e293b")
    )

    story = []

    # --- Header Section ---
    story.append(Paragraph("GOODNESS SUPERMARKET", brand_style))
    story.append(Paragraph("Terminal 01 • Fast & Secure Checkout", header_style))
    story.append(Spacer(1, 4 * mm))

    # Info Table (Ref, Date, Cashier)
    info_data = [
        [Paragraph(f"<b>RECEIPT:</b> #{sale.id:06d}", label_style),
         Paragraph(f"<b>DATE:</b> {sale.created_at.strftime('%d %b %Y, %H:%M')}", header_style)],
        [Paragraph(f"<b>CASHIER:</b> {sale.user.get_full_name() or sale.user.username}".upper(), header_style), ""]
    ]
    itbl = Table(info_data, colWidths=[60 * mm, 60 * mm])
    itbl.setStyle(TableStyle([('ALIGN', (1, 0), (1, -1), 'RIGHT')]))
    story.append(itbl)

    story.append(Spacer(1, 2 * mm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0")))
    story.append(Spacer(1, 4 * mm))

    # --- Items Table ---
    # Header: Item | Price | Qty | Total
    data = [[
        Paragraph("<b>ITEM</b>", label_style),
        Paragraph("<b>PRICE</b>", label_style),
        Paragraph("<b>QTY</b>", label_style),
        Paragraph("<b>TOTAL</b>", label_style)
    ]]

    for item in sale.items.select_related("product"):
        data.append([
            item.product.name[:30],
            f"{item.unit_price:.2f}",
            str(item.quantity),
            f"{(float(item.unit_price) * item.quantity):.2f}"
        ])

    tbl = Table(data, colWidths=[55 * mm, 25 * mm, 15 * mm, 25 * mm])
    tbl.setStyle(TableStyle([
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor("#334155")),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('LINEBELOW', (0, 0), (-1, 0), 1, colors.HexColor("#1e293b")),  # Header underline
        ('LINEBELOW', (0, 1), (-1, -2), 0.25, colors.HexColor("#f1f5f9")),  # Row separators
    ]))
    story.append(tbl)

    story.append(Spacer(1, 6 * mm))

    # --- Totals Section ---
    # We create a nested table for the summary to align it to the right
    summary_data = [
        ["Subtotal", f"GHS {sale.subtotal:.2f}"],
        ["Discount", f"-GHS {sale.discount:.2f}"],
        ["Tax", f"GHS {sale.tax:.2f}"],
        [Paragraph("<b>TOTAL AMOUNT</b>", label_style),
         Paragraph(f"<b>GHS {sale.total_amount:.2f}</b>", brand_style)],
    ]

    stbl = Table(summary_data, colWidths=[85 * mm, 35 * mm])
    stbl.setStyle(TableStyle([
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -2), 9),
        ('TEXTCOLOR', (0, 0), (0, -2), colors.HexColor("#64748b")),
        ('TOPPADDING', (0, 3), (-1, 3), 4),
        ('LINEABOVE', (0, 3), (-1, 3), 1, colors.HexColor("#10b981")),  # Emerald Green Line
    ]))
    story.append(stbl)

    # --- Payment Details ---
    story.append(Spacer(1, 8 * mm))
    payment = sale.payments.first()
    if payment:
        method_name = payment.method.replace('_', ' ').upper()
        p_data = [[f"PAYMENT METHOD: {method_name}"]]

        if payment.change_given > 0:
            p_data.append([f"CHANGE RETURNED: GHS {payment.change_given:.2f}"])

        ptbl = Table(p_data, colWidths=[120 * mm])
        ptbl.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor("#1e293b")),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f0fdf4")),  # Light emerald tint
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#dcfce7")),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(ptbl)

    # --- Footer ---
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph("Thank you for shopping with us!", header_style))
    story.append(Paragraph("Please keep this receipt for returns.", header_style))

    doc.build(story)
    buffer.seek(0)
    return buffer