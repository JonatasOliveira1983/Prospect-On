import os
import json
from src.utils.logger import logger
from src.utils.usage_monitor import UsageMonitor
from src.utils.deepseek_client import DeepSeekClient

class AnalystAgent:
    """
    Agente especialista em NLP (DeepSeek).
    Analisa contexto comercial e documentos para a ProspectOne com dados estritamente reais (Zero Mock Data).
    """
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.monitor = UsageMonitor()
        self.client = DeepSeekClient(api_key=self.api_key) if self.api_key else None

    def analyze_business_context(self, business_data):
        if not self.client:
            return self._empty_commercial_analysis()

        prompt = f"""
        Você é um analista de prospecção especializado em identificar oportunidades para a ProspectOne.
        Analise os dados deste lead extraídos do Google Maps:
        {json.dumps(business_data, indent=2)}
        
        Responda APENAS em JSON:
        {{
            "publico_alvo": "string",
            "presenca_digital": "Fraca|Media|Forte",
            "pontos_fortes": ["string"],
            "pontos_fracos": ["string"],
            "match_prospectone_score": float,
            "argumento_abordagem": "string",
            "servico_recomendado": "string"
        }}
        """
        
        try:
            response = self.client.generate_content(contents=[prompt])
            if not response:
                return self._empty_commercial_analysis()
            
            # Registra uso
            self.monitor.log_usage("deepseek-chat")
            
            result = response.text.strip()
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0].strip()
            return json.loads(result)
        except Exception as e:
            logger.error(f"AnalystAgent: Erro na análise comercial: {e}")
            return self._empty_commercial_analysis()

    def _empty_commercial_analysis(self):
        return {
            "publico_alvo": "Condomínio Predial / Edificação",
            "presenca_digital": "Pendente de análise",
            "pontos_fortes": [],
            "pontos_fracos": [],
            "match_prospectone_score": 0.0,
            "argumento_abordagem": "Pendente de vistoria ou contato direto.",
            "servico_recomendado": "Vistoria técnica presencial"
        }

    def analyze_document(self, text):
        if not self.client:
            return self._empty_analysis()

        prompt = f"""
        Analise o texto de condomínio e extraia informações sobre obras.
        Responda APENAS em JSON:
        {{
            "obra_detectada": bool,
            "servico": "tipo de servico",
            "valor_estimado": float,
            "data_prevista": "data",
            "urgencia_score": float (0-10),
            "argumento_venda": "argumento persuasivo"
        }}
        Texto: {text[:4000]}
        """
        
        try:
            response = self.client.generate_content(contents=[prompt])
            if not response:
                return self._empty_analysis()
            
            result = response.text.strip()
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0].strip()
            return json.loads(result)
        except Exception as e:
            logger.error(f"AnalystAgent: Erro na análise Gemini: {e}")
            return self._empty_analysis()

    def _empty_analysis(self):
        return {
            "obra_detectada": False,
            "servico": "Não identificado / Em análise",
            "valor_estimado": 0.0,
            "urgency_score": 0.0,
            "argumento_venda": "Sem dados suficientes para estimativa sem vistoria."
        }

if __name__ == "__main__":
    agent = AnalystAgent()
