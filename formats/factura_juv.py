import re
from text_extractor import TextExtractor

class FacturaExtractorJuv(TextExtractor):
    """
    Clase para extraer datos específicos del formato de factura JUV.
    """

    def extract_data(self):
        """
        Extrae los datos requeridos de la factura usando expresiones regulares
        específicas para el formato JUV.
        """
        extracted_data = {}
        # --- NIT ---
        nit_patterns = [
            r'NIT[:\s]*([0-9.\-]+)',
            r'N\.?I\.?T\.?[:\s]*([0-9\-]+)',
        ]
        extracted_data['nit'] = self._search_patterns(nit_patterns)

        # --- FECHA ---
        fecha_patterns = [
            r'FECHA[:\s]*(\d{2}/\d{2}/\d{4})',
            r'Fecha de emisión[:\s]*(\d{2}-\d{2}-\d{4})',
        ]
        extracted_data['fecha'] = self._search_patterns(fecha_patterns)

        # --- RAZÓN SOCIAL ---
        razon_patterns = [
            r'RAZÓN SOCIAL[:\s]*([^\n]+)',
            r'CLIENTE[:\s]*([^\n]+)',
            r'EMISOR[:\s]*([^\n]+)',
        ]
        extracted_data['razon_social'] = self._search_patterns(razon_patterns)

        # --- NÚMERO DE FACTURA ---
        factura_patterns = [
            r'FACTURA[:\s]*([A-Z0-9\-]+)',
            r'No\. Factura[:\s]*([A-Z0-9\-]+)',
        ]
        extracted_data['numero_factura'] = self._search_patterns(factura_patterns)

        # --- SUBTOTAL ---
        subtotal_patterns = [
            r'SUBTOTAL[:\s]*([0-9.,]+)',
        ]
        extracted_data['subtotal'] = self._search_patterns(subtotal_patterns)

        # --- IMPUESTOS ---
        impuestos_patterns = [
            r'IVA[:\s]*([0-9.,]+)',
            r'IMPUESTOS[:\s]*([0-9.,]+)',
        ]
        extracted_data['valor_impuestos'] = self._search_patterns(impuestos_patterns)

        # --- TOTAL ---
        total_patterns = [
            r'TOTAL[:\s]*([0-9.,]+)',
            r'VALOR TOTAL[:\s]*([0-9.,]+)',
        ]
        extracted_data['valor_total'] = self._search_patterns(total_patterns)

        return extracted_data

    def _search_patterns(self, patterns):
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                try:
                    return match.group(1).strip()
                except IndexError:
                    return match.group(0).strip()
        return ""

    def process(self):
        if not self.extract_text_tesseract():
            return False, []
        extracted_data = self.extract_data()
        required_fields = ['nit', 'fecha', 'razon_social', 'numero_factura', 'valor_total']
        missing = [f for f in required_fields if not extracted_data.get(f)]
        if missing:
            return False, missing
        return True, extracted_data
    

    @staticmethod
    def matches(text):
        if not isinstance(text, str):
            return False
        text_upper = text.upper()
        return "FACTURA POR CUOTAS" in text_upper or "PAGO EN CUOTAS" in text_upper

