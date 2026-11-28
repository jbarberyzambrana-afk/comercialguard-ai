from pathlib import Path
from fpdf import FPDF

def generar_catalogo():
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    # --- PAGINA 1 ---
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(0, 10, "CATALOGO COMERCIAL Y POLITICAS DE VENTA 2026\nAlimentos del Oriente S.A. (Marca Comercial: NutriCrisp)")
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "1. PRESENTACION DE LA EMPRESA\n"
        "Alimentos del Oriente S.A. es una industria boliviana dedicada a la elaboracion de galletas, "
        "snacks horneados y cereales de desayuno con distribucion nacional en Santa Cruz, La Paz y Cochabamba. "
        "Todos nuestros productos cuentan con registro sanitario SENASAG vigente y control de calidad ISO 22000.\n\n"
        "2. LINEA DE GALLETAS\n"
        "- Galletas Avena y Miel (SKU: GAL-001): Paquete de 180 g. Ingredientes: harina de trigo fortificada, "
        "hojuelas de avena integral (25%), miel natural, aceite vegetal y esencia de vainilla. "
        "Alergenos: contiene gluten; puede contener trazas de soya. Vida util: 9 meses. "
        "Precio mayorista: Bs 144 por caja de 24 unidades (Bs 6.00 c/u). Precio sugerido al publico: Bs 8.50.\n\n"
        "- Galletas ChocoChips Clásicas (SKU: GAL-002): Paquete de 150 g. Ingredientes: harina de trigo, "
        "chispas de chocolate semiamargo (22%), azucar, manteca vegetal y cacao en polvo. "
        "Alergenos: contiene gluten, leche y lecitina de soya. Vida util: 8 meses. "
        "Precio mayorista: Bs 168 por caja de 24 unidades (Bs 7.00 c/u). Precio sugerido al publico: Bs 9.50.\n\n"
        "- Galletas Integrales Sin Azucar (SKU: GAL-003): Paquete de 160 g. Endulzadas con stevia natural, "
        "alto contenido de fibra (6 g por porcion). Apta para consumidores que buscan reducir el consumo de azucar. "
        "Precio mayorista: Bs 192 por caja de 24 unidades (Bs 8.00 c/u). Precio sugerido al publico: Bs 11.00."
    ))

    # --- PAGINA 2 ---
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.multi_cell(0, 9, "3. LINEA DE SNACKS Y CEREALES")
    pdf.ln(3)

    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "SNACKS HORNEADOS\n"
        "- Nachos de Maiz Queso Cheddar (SKU: SNK-101): Bolsa metalizada de 120 g. Elaborados con maiz "
        "seleccionado no transgenico, horneados con 30% menos grasa que los snacks fritos tradicionales. "
        "Libre de gluten (Certificado Sin TACC). Vida util: 6 meses. "
        "Precio mayorista: Bs 130 por caja de 20 unidades (Bs 6.50 c/u). Precio sugerido al publico: Bs 9.00.\n\n"
        "- Bastones de Quinoa y Sal Marina (SKU: SNK-102): Bolsa de 90 g. Elaborados con harina de quinoa real "
        "boliviana (40%) y arroz. Producto vegano y libre de gluten. Vida util: 7 meses. "
        "Precio mayorista: Bs 150 por caja de 20 unidades (Bs 7.50 c/u). Precio sugerido al publico: Bs 10.50.\n\n"
        "CEREALES DE DESAYUNO\n"
        "- Hojuelas de Maiz Crocantes (SKU: CER-201): Caja de 400 g. Enriquecidas con hierro, zinc y vitaminas "
        "del complejo B. Vida util: 12 meses. "
        "Precio mayorista: Bs 180 por caja master de 12 unidades (Bs 15.00 c/u). Precio sugerido al publico: Bs 20.00.\n\n"
        "- Granola Energetica Andina (SKU: CER-202): Bolsa ziploc de 350 g. Mezcla de avena tostada, quinua "
        "insuflada, almendras, pasas y miel de cana. Vida util: 10 meses. "
        "Precio mayorista: Bs 240 por caja master de 12 unidades (Bs 20.00 c/u). Precio sugerido al publico: Bs 27.00."
    ))

    # --- PAGINA 3 ---
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.multi_cell(0, 9, "4. POLITICAS COMERCIALES, DESCUENTOS Y ENTREGAS")
    pdf.ln(3)

    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "PEDIDOS MINIMOS Y DESCUENTOS POR VOLUMEN\n"
        "- Pedido minimo para distribucion mayorista: 10 cajas surtidas.\n"
        "- Descuento Nivel 1 (20 a 49 cajas): 5% de descuento directo sobre factura.\n"
        "- Descuento Nivel 2 (50 a 99 cajas): 8% de descuento directo sobre factura.\n"
        "- Descuento Nivel 3 (100 cajas o mas): 12% de descuento directo mas bonificacion de 2 cajas gratis "
        "de Galletas Avena y Miel (GAL-001).\n"
        "- Nota importante: Los descuentos por volumen no son acumulables con promociones temporales de liquidacion.\n\n"
        "CONDICIONES DE PAGO Y CREDITO\n"
        "- Clientes nuevos: Pago al contado (transferencia bancaria, QR o efectivo contra entrega) durante los "
        "primeros 3 pedidos.\n"
        "- Clientes recurrentes: Linea de credito a 15 o 30 dias calendario previa evaluacion comercial y firma de contrato.\n\n"
        "TIEMPOS DE ENTREGA Y DEVOLUCIONES\n"
        "- Entregas en area urbana de Santa Cruz: 24 horas habiles desde la confirmacion del pedido.\n"
        "- Envios interdepartamentales (La Paz y Cochabamba): 48 a 72 horas habiles mediante transporte refrigerado/seco.\n"
        "- Politica de devoluciones: Se aceptan cambios o notas de credito unicamente por defectos de fabricacion, "
        "empaques danados en transporte o productos con menos de 30 dias de vigencia al momento de la recepcion. "
        "El reclamo debe reportarse en un plazo maximo de 48 horas tras la entrega al correo reclamos@nutricrisp.bo "
        "o al WhatsApp comercial +591 700-12345."
    ))

    output_path = Path("docs") / "catalogo_comercial.pdf"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(output_path))
    print(f"Catalogo generado correctamente en: {output_path}")

if __name__ == "__main__":
    generar_catalogo()