"""
Gera dados/dataset_legivel.csv a partir do CSV original do Kaggle, com a MESMA limpeza do trabalho anterior
(notebook trabalho_ml_salarios.ipynb, seção 2), mas com os textos em português e por extenso.

    python preparar_dados.py

Dataset: Global Salary Data by Skill & Role (Fliar Research, Kaggle, CC BY-NC-SA 4.0).
O dataset legível é usado pelas estatísticas, pelos fatos do RAG, pelos casos semelhantes E pelo treino
(treinar.py): o pré-processamento (one-hot, escala, flags do título) fica DENTRO do Pipeline salvo.
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
ORIGINAL = BASE / "dados" / "original" / "skill_salary_percentiles_global_sample.csv"
SAIDA = BASE / "dados" / "dataset_legivel.csv"

PAISES = {
    "US": "Estados Unidos", "CA": "Canadá", "FR": "França", "IN": "Índia", "DE": "Alemanha", "SG": "Singapura",
    "NL": "Países Baixos", "GB": "Reino Unido", "AT": "Áustria", "CH": "Suíça", "ES": "Espanha",
}
AREAS = {
    "other": "Outras áreas", "healthcare": "Saúde", "manufacturing": "Indústria e produção", "sales": "Vendas",
    "retail-hospitality": "Varejo e hotelaria", "finance": "Finanças", "logistics": "Logística",
    "admin": "Administrativo", "software-eng": "Engenharia de software", "operations": "Operações",
    "education": "Educação", "construction": "Construção", "marketing": "Marketing",
    "customer-service": "Atendimento ao cliente", "hr": "Recursos humanos", "product": "Produto", "design": "Design",
    "legal": "Jurídico", "data": "Dados", "science-research": "Ciência e pesquisa", "security": "Segurança",
    "it-support": "Suporte de TI", "devops-cloud": "DevOps e nuvem",
}
SENIORIDADES = {
    "intern": "Estágio", "entry": "Júnior", "mid": "Pleno", "senior": "Sênior", "lead": "Líder",
    "manager": "Gerente", "director": "Diretor", "executive": "Executivo",
}
SETORES = {
    "Healthcare & Pharma": "Saúde e farmacêutico", "Engineering & Manufacturing": "Engenharia e indústria",
    "Banking, Finance & Accounts": "Bancos, finanças e contabilidade", "Logistics & Supply Chain": "Logística e suprimentos",
    "Software & IT": "Software e TI", "Operations & Consulting": "Operações e consultoria",
    "Sales & Business Development": "Vendas e desenvolvimento de negócios", "Admin & Office Support": "Administrativo e escritório",
    "Hospitality & Food": "Hotelaria e alimentação", "Education & Training": "Educação e treinamento",
    "Customer Service & BPO": "Atendimento ao cliente e BPO", "Marketing, Media & Communications": "Marketing, mídia e comunicação",
    "Construction & Real Estate": "Construção e imóveis", "Retail & E-commerce": "Varejo e e-commerce",
    "Facilities & Maintenance": "Manutenção e facilities", "Human Resources": "Recursos humanos",
    "Community & Social Service": "Serviço social e comunitário", "Legal & Compliance": "Jurídico e compliance",
    "Personal Care & Services": "Cuidados pessoais e serviços", "Science & Research": "Ciência e pesquisa",
    "Security & Protective Services": "Segurança e vigilância", "Data & Analytics": "Dados e analytics",
    "Product, Design & UX": "Produto, design e UX", "Agriculture": "Agricultura", "Military": "Militar",
}
NAO_INFORMADA, NAO_INFORMADO, OUTROS = "Não informada", "Não informado", "Outros países"

df = pd.read_csv(ORIGINAL)
n0 = len(df)
# mesma limpeza do trabalho anterior
df = df.drop_duplicates(subset="posting_id", keep="first")          # re-publicações do mesmo anúncio
df = df[df["salary_mid_usd"] >= 1_000]                              # salários implausíveis (< US$ 1.000/ano)
for c in ["role_family", "seniority", "industry_category", "job_title"]:
    df[c] = df[c].str.strip()

cont = df["country"].value_counts()
pais = df["country"].where(df["country"].map(cont) >= 100, "OUTROS")  # países com < 100 vagas -> "Outros países"
legivel = pd.DataFrame({
    "pais": pais.map(PAISES).fillna(OUTROS),
    "pais_original": df["country_name"].fillna("Não informado"),
    "area": df["role_family"].map(AREAS).fillna("Outras áreas"),
    "senioridade": df["seniority"].map(SENIORIDADES).fillna(NAO_INFORMADA),
    "setor": df["industry_category"].map(SETORES).fillna(NAO_INFORMADO),
    "titulo": df["job_title"].fillna(""),
    "ano": pd.to_datetime(df["posted_month"], format="%Y-%m").dt.year,
    "salario_anual_usd": df["salary_mid_usd"].astype(int),
})
legivel = legivel[legivel["titulo"].str.len() > 0]                    # 1 vaga sem título
assert legivel.notna().all().all(), legivel.isna().sum()
legivel.to_csv(SAIDA, index=False)
print(f"{n0:,} linhas no original -> {len(legivel):,} no dataset legível ({SAIDA})")
print(legivel.head())
