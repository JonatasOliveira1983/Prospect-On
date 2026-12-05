import sqlite3
import json
import os
from datetime import datetime
from src.utils.logger import logger
from src.utils.turso_client import TursoConnection, is_turso_configured

class Database:
    def _is_valid_postgres_url(self, url: str) -> bool:
        if not url:
            return False
        url_lower = url.lower()
        if not (url_lower.startswith("postgres://") or url_lower.startswith("postgresql://")):
            return False
        if "sua_url" in url_lower or "<" in url_lower or "placeholder" in url_lower:
            return False
        return True

    def __init__(self, db_path=None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.db_path = os.path.join(base_dir, "data", "prospecton.db")
        else:
            self.db_path = db_path
        self.is_postgres = False
        
        db_url = os.environ.get("DATABASE_URL")
        if self._is_valid_postgres_url(db_url):
            self.is_postgres = True
        else:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
        try:
            self._create_tables()
        except Exception as e:
            logger.error(f"DB: Falha ao criar tabelas: {e}")
            self.is_postgres = False

    def _get_connection(self):
        db_url = os.environ.get("DATABASE_URL")
        if self._is_valid_postgres_url(db_url):
            try:
                import psycopg2
                import urllib.parse
                # Railway PostgreSQL precisa de sslmode via query string
                parsed = urllib.parse.urlparse(db_url)
                qs = dict(urllib.parse.parse_qsl(parsed.query))
                if 'sslmode' not in qs:
                    qs['sslmode'] = 'require'
                qs['connect_timeout'] = '10'
                new_query = urllib.parse.urlencode(qs)
                pg_url = urllib.parse.urlunparse(parsed._replace(query=new_query))
                conn = psycopg2.connect(pg_url)
                self.is_postgres = True
                logger.info("DB: Conectado ao PostgreSQL com sucesso.")
                return conn
            except ImportError:
                logger.error("DB: DATABASE_URL detectada, mas 'psycopg2' não está instalado. Fallback para SQLite.")
            except Exception as e:
                logger.error(f"DB: FALHA CRÍTICA ao conectar PostgreSQL: {e}")
                logger.error(f"DB: ATENÇÃO — Dados serão salvos em SQLite LOCAL (efêmero no Railway). Configure SSL corretamente.")
                logger.error(f"DB: URL usada: {db_url[:50]}... | sslmode={qs.get('sslmode', 'N/A')}")
        
        if is_turso_configured():
            try:
                self.is_postgres = False
                return TursoConnection(
                    os.environ["TURSO_DATABASE_URL"],
                    os.environ["TURSO_AUTH_TOKEN"],
                )
            except Exception as e:
                logger.error(f"DB: Falha ao conectar ao Turso Cloud, usando fallback SQLite local: {e}")

        import sqlite3
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.is_postgres = False
        return sqlite3.connect(self.db_path)

    def _run_query(self, conn, query, params=()):
        if self.is_postgres:
            query = query.replace("?", "%s")
            cur = conn.cursor()
            cur.execute(query, params)
            return cur
        else:
            return conn.execute(query, params)

    def _create_tables(self):
        with self._get_connection() as conn:
            # 0. Tabela de Usuários (Controle de Acesso)
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS users (
                        id SERIAL PRIMARY KEY,
                        email VARCHAR(255) UNIQUE NOT NULL,
                        password VARCHAR(255) NOT NULL,
                        name VARCHAR(255) NOT NULL,
                        role VARCHAR(50) NOT NULL,
                        phone VARCHAR(50),
                        document VARCHAR(50),
                        created_at VARCHAR(100)
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        email TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL,
                        name TEXT NOT NULL,
                        role TEXT NOT NULL,
                        phone TEXT,
                        document TEXT,
                        created_at TEXT
                    )
                """)
            
            # Seed de administradores padrão
            now_str = datetime.now().isoformat()
            if self.is_postgres:
                self._run_query(conn, """
                    INSERT INTO users (email, password, name, role, phone, document, created_at)
                    VALUES ('joao.ottopinturas@gmail.com', '123', 'João Otto', 'admin', '11999999999', 'N/D', %s)
                    ON CONFLICT (email) DO NOTHING
                """, (now_str,))
                self._run_query(conn, """
                    INSERT INTO users (email, password, name, role, phone, document, created_at)
                    VALUES ('jonatasprojetos2013@gmail.com', '123', 'Jonatas Oliveira', 'admin', '11999999999', 'N/D', %s)
                    ON CONFLICT (email) DO NOTHING
                """, (now_str,))
            else:
                self._run_query(conn, """
                    INSERT OR IGNORE INTO users (email, password, name, role, phone, document, created_at)
                    VALUES ('joao.ottopinturas@gmail.com', '123', 'João Otto', 'admin', '11999999999', 'N/D', ?)
                """, (now_str,))
                self._run_query(conn, """
                    INSERT OR IGNORE INTO users (email, password, name, role, phone, document, created_at)
                    VALUES ('jonatasprojetos2013@gmail.com', '123', 'Jonatas Oliveira', 'admin', '11999999999', 'N/D', ?)
                """, (now_str,))

            # 1. Tabela principal leads
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS leads (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    address TEXT,
                    lat REAL,
                    lng REAL,
                    score REAL,
                    justification TEXT,
                    category TEXT,
                    responsavel_nome TEXT,
                    responsavel_contato TEXT,
                    vision_image_path TEXT,
                    vision_image_url TEXT,
                    satellite_image_path TEXT,
                    vision_analysis_json TEXT,
                    market_json TEXT,
                    valuation_json TEXT,
                    financial_health_json TEXT,
                    demand_json TEXT, 
                    source TEXT,      
                    urgency_score REAL, 
                    is_confirmed BOOLEAN DEFAULT FALSE,
                    email TEXT,
                    social_url TEXT,
                    booking_url TEXT,
                    scanned_at TEXT,
                    enriched_at TEXT,
                    interaction_notes TEXT,
                    return_date TEXT,
                    email_sent_at TEXT,
                    is_favorite BOOLEAN DEFAULT FALSE,
                    contact_status TEXT DEFAULT 'Aguardando Abordagem',
                    intencao_ativa BOOLEAN DEFAULT FALSE,
                    resumo_sinal TEXT,
                    link_fonte TEXT,
                    score_urgencia INTEGER DEFAULT 0,
                    categoria_demanda TEXT,
                    pilar TEXT DEFAULT 'A',
                    crm_notes TEXT,
                    crm_response TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            
            # 2. Tabela blindada leads_quentes (Migração para chave composta com user_id)
            has_user_id = False
            if not self.is_postgres:
                try:
                    cursor = conn.execute("PRAGMA table_info(leads_quentes)")
                    columns = [row[1] for row in cursor.fetchall()]
                    if columns and "user_id" in columns:
                        has_user_id = True
                    elif columns:
                        logger.info("DB: Migrando leads_quentes para suportar chaves compostas e user_id...")
                        conn.execute("ALTER TABLE leads_quentes RENAME TO leads_quentes_old")
                except sqlite3.OperationalError:
                    pass
            else:
                try:
                    cur = conn.cursor()
                    # Verificar se a tabela existe antes de fazer qualquer alteracao
                    cur.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'leads_quentes')")
                    table_exists = cur.fetchone()[0]
                    if table_exists:
                        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='leads_quentes' AND column_name='user_id'")
                        if cur.fetchone():
                            has_user_id = True
                        else:
                            cur.execute("ALTER TABLE leads_quentes RENAME TO leads_quentes_old")
                    else:
                        has_user_id = True  # Nao precisa fazer migracao se a tabela nao existe
                except Exception as ex:
                    logger.warning(f"DB: Erro ao verificar leads_quentes: {ex}")
                    try:
                        conn.rollback()
                    except:
                        pass

            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS leads_quentes (
                    id TEXT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    address TEXT,
                    lat REAL,
                    lng REAL,
                    score REAL,
                    justification TEXT,
                    category TEXT,
                    responsavel_nome TEXT,
                    responsavel_contato TEXT,
                    vision_image_path TEXT,
                    vision_image_url TEXT,
                    satellite_image_path TEXT,
                    vision_analysis_json TEXT,
                    market_json TEXT,
                    valuation_json TEXT,
                    financial_health_json TEXT,
                    demand_json TEXT, 
                    source TEXT,      
                    urgency_score REAL, 
                    is_confirmed BOOLEAN DEFAULT FALSE,
                    email TEXT,
                    social_url TEXT,
                    booking_url TEXT,
                    scanned_at TEXT,
                    enriched_at TEXT,
                    interaction_notes TEXT,
                    return_date TEXT,
                    email_sent_at TEXT,
                    is_favorite BOOLEAN DEFAULT TRUE,
                    contact_status TEXT DEFAULT 'Aguardando Abordagem',
                    intencao_ativa BOOLEAN DEFAULT FALSE,
                    resumo_sinal TEXT,
                    link_fonte TEXT,
                    score_urgencia INTEGER DEFAULT 0,
                    categoria_demanda TEXT,
                    pilar TEXT DEFAULT 'A',
                    crm_notes TEXT,
                    crm_response TEXT,
                    created_at TEXT,
                    updated_at TEXT,
                    PRIMARY KEY (id, user_id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Concluir migração SQLite se necessário
            if not has_user_id and not self.is_postgres:
                try:
                    # Verificar se a tabela temporária velha realmente existe
                    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='leads_quentes_old'")
                    if cursor.fetchone():
                        # Obter id de joao.ottopinturas@gmail.com
                        uid_row = conn.execute("SELECT id FROM users WHERE email = 'joao.ottopinturas@gmail.com'").fetchone()
                        uid = uid_row[0] if uid_row else 1
                        
                        cols_str = "id, name, address, lat, lng, score, justification, category, responsavel_nome, responsavel_contato, vision_image_path, vision_image_url, satellite_image_path, vision_analysis_json, market_json, valuation_json, financial_health_json, demand_json, source, urgency_score, is_confirmed, email, social_url, booking_url, scanned_at, enriched_at, interaction_notes, return_date, email_sent_at, is_favorite, contact_status, intencao_ativa, resumo_sinal, link_fonte, score_urgencia, categoria_demanda, pilar"
                        
                        self._run_query(conn, f"""
                            INSERT INTO leads_quentes (
                                user_id, {cols_str}
                            )
                            SELECT ?, {cols_str} FROM leads_quentes_old
                        """, (uid,))
                        
                        self._run_query(conn, "DROP TABLE leads_quentes_old")
                        logger.info("DB: Migração de leads_quentes SQLite concluída com sucesso!")
                except Exception as me:
                    logger.error(f"DB: Erro na migração SQLite de leads_quentes: {me}")

            # Migração de colunas na principal apenas se for SQLite local
            if not self.is_postgres:
                cols = [
                    ("interaction_notes", "TEXT"), 
                    ("return_date", "TEXT"), 
                    ("email_sent_at", "TEXT"),
                    ("is_favorite", "BOOLEAN DEFAULT 0"),
                    ("contact_status", "TEXT DEFAULT 'Aguardando Abordagem'"),
                    ("intencao_ativa", "BOOLEAN DEFAULT 0"),
                    ("resumo_sinal", "TEXT"),
                    ("link_fonte", "TEXT"),
                    ("score_urgencia", "INTEGER DEFAULT 0"),
                    ("categoria_demanda", "TEXT"),
                    ("pilar", "TEXT DEFAULT 'A'"),
                    ("crm_notes", "TEXT"),
                    ("crm_response", "TEXT"),
                    ("created_at", "TEXT"),
                    ("updated_at", "TEXT")
                ]
                for col, col_type in cols:
                    try:
                        conn.execute(f"ALTER TABLE leads ADD COLUMN {col} {col_type}")
                    except sqlite3.OperationalError:
                        pass

                # Migracao leads_quentes: adicionar colunas faltantes
                lq_cols = [
                    ("crm_notes", "TEXT"),
                    ("crm_response", "TEXT"),
                    ("created_at", "TEXT"),
                    ("updated_at", "TEXT"),
                ]
                for col, col_type in lq_cols:
                    try:
                        conn.execute(f"ALTER TABLE leads_quentes ADD COLUMN {col} {col_type}")
                    except sqlite3.OperationalError:
                        pass

            # 3. Tabela de estatísticas de uso (IA)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS usage_stats (
                    service TEXT PRIMARY KEY,
                    calls_today INTEGER DEFAULT 0,
                    total_calls INTEGER DEFAULT 0,
                    last_used TEXT
                )
            """)
            
            # 5. Tabela de Demandas Privadas Reais (Condomínios, Shoppings, Hospitais - ZERO MOCK)
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS private_demands (
                        id VARCHAR(255) PRIMARY KEY,
                        title VARCHAR(255) NOT NULL,
                        target_name VARCHAR(255) NOT NULL,
                        entity_type VARCHAR(50) NOT NULL,
                        description TEXT,
                        city VARCHAR(100),
                        neighborhood VARCHAR(100),
                        address TEXT,
                        phone VARCHAR(50),
                        email VARCHAR(100),
                        source_url TEXT,
                        urgency VARCHAR(50) DEFAULT 'Alta',
                        score_urgencia INTEGER DEFAULT 85,
                        verified_at VARCHAR(100),
                        created_at VARCHAR(100),
                        is_mock BOOLEAN DEFAULT FALSE
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS private_demands (
                        id TEXT PRIMARY KEY,
                        title TEXT NOT NULL,
                        target_name TEXT NOT NULL,
                        entity_type TEXT NOT NULL,
                        description TEXT,
                        city TEXT,
                        neighborhood TEXT,
                        address TEXT,
                        phone TEXT,
                        email TEXT,
                        source_url TEXT,
                        urgency TEXT DEFAULT 'Alta',
                        score_urgencia INTEGER DEFAULT 85,
                        verified_at TEXT,
                        created_at TEXT,
                        is_mock BOOLEAN DEFAULT 0,
                        lat REAL,
                        lng REAL
                    )
                """)

            # Migração de colunas lat, lng e vision_image_url em private_demands
            if not self.is_postgres:
                for col_name, col_type in [("lat", "REAL"), ("lng", "REAL"), ("vision_image_url", "TEXT")]:
                    try:
                        conn.execute(f"ALTER TABLE private_demands ADD COLUMN {col_name} {col_type}")
                    except sqlite3.OperationalError:
                        pass

            # 4. Tabela de Histórico de Buscas
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS search_history (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        user_name VARCHAR(255) NOT NULL,
                        user_email VARCHAR(255) NOT NULL,
                        city VARCHAR(255) NOT NULL,
                        pilares VARCHAR(255) NOT NULL,
                        total_leads INTEGER NOT NULL,
                        leads_a INTEGER DEFAULT 0,
                        leads_b INTEGER DEFAULT 0,
                        leads_c INTEGER DEFAULT 0,
                        leads_json TEXT,
                        searched_at VARCHAR(100) NOT NULL,
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS search_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        user_name TEXT NOT NULL,
                        user_email TEXT NOT NULL,
                        city TEXT NOT NULL,
                        pilares TEXT NOT NULL,
                        total_leads INTEGER NOT NULL,
                        leads_a INTEGER DEFAULT 0,
                        leads_b INTEGER DEFAULT 0,
                        leads_c INTEGER DEFAULT 0,
                        leads_json TEXT,
                        searched_at TEXT NOT NULL,
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)

            # 5. Tabela de Mensagens do Chat por Lead
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS lead_messages (
                        id SERIAL PRIMARY KEY,
                        lead_id VARCHAR(255) NOT NULL,
                        user_id INTEGER NOT NULL,
                        user_name VARCHAR(255) NOT NULL,
                        message TEXT NOT NULL,
                        created_at VARCHAR(100) NOT NULL,
                        is_read BOOLEAN DEFAULT FALSE,
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS lead_messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        lead_id TEXT NOT NULL,
                        user_id INTEGER NOT NULL,
                        user_name TEXT NOT NULL,
                        message TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        is_read BOOLEAN DEFAULT 0,
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)

            # 5. Perfil / Personificação de Nicho por Usuário (Isolamento Multi-Tenant)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id INTEGER PRIMARY KEY,
                    niche TEXT DEFAULT '',
                    company_name TEXT DEFAULT '',
                    cnpj TEXT DEFAULT '',
                    cnaes TEXT DEFAULT '',
                    target_ufs TEXT DEFAULT 'BRASIL',
                    target_cities TEXT DEFAULT '',
                    capacity_notes TEXT DEFAULT '',
                    min_margin REAL DEFAULT 15.0,
                    preferences_json TEXT DEFAULT '{}',
                    updated_at TEXT
                )
            """)

            # 6. Histórico de Buscas de Licitações por Usuário
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS bidding_searches (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        query TEXT,
                        niche TEXT,
                        uf TEXT,
                        city TEXT,
                        date_from TEXT,
                        date_to TEXT,
                        modality TEXT,
                        total_found INTEGER DEFAULT 0,
                        results_json TEXT,
                        created_at TEXT
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS bidding_searches (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        query TEXT,
                        niche TEXT,
                        uf TEXT,
                        city TEXT,
                        date_from TEXT,
                        date_to TEXT,
                        modality TEXT,
                        total_found INTEGER DEFAULT 0,
                        results_json TEXT,
                        created_at TEXT
                    )
                """)

            # 7. Planilha de Oportunidades Salvas e Dossiês por Usuário
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS saved_opportunities (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    pncp_id TEXT NOT NULL,
                    orgao TEXT,
                    objeto TEXT,
                    uf TEXT,
                    city TEXT,
                    modality TEXT,
                    edital_number TEXT,
                    estimated_value REAL DEFAULT 0,
                    session_date TEXT,
                    publish_date TEXT,
                    pncp_url TEXT,
                    edital_links_json TEXT,
                    dossier_json TEXT,
                    laya_status TEXT,
                    laya_score INTEGER DEFAULT 0,
                    notes TEXT DEFAULT '',
                    status TEXT DEFAULT 'SALVA',
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            conn.commit()

    def save_interaction(self, lead_id, notes, return_date, contact_status='Aguardando Abordagem', email_sent_at=None, vision_image_url=None, user_id=None):
        try:
            with self._get_connection() as conn:
                # 1. Atualizar na tabela leads principal
                if email_sent_at and vision_image_url:
                    self._run_query(conn, """
                        UPDATE leads 
                        SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?, vision_image_url = ?
                        WHERE id = ?
                    """, (notes, return_date, contact_status, email_sent_at, vision_image_url, lead_id))
                elif email_sent_at:
                    self._run_query(conn, """
                        UPDATE leads 
                        SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?
                        WHERE id = ?
                    """, (notes, return_date, contact_status, email_sent_at, lead_id))
                elif vision_image_url:
                    self._run_query(conn, """
                        UPDATE leads 
                        SET interaction_notes = ?, return_date = ?, contact_status = ?, vision_image_url = ?
                        WHERE id = ?
                    """, (notes, return_date, contact_status, vision_image_url, lead_id))
                else:
                    self._run_query(conn, """
                        UPDATE leads 
                        SET interaction_notes = ?, return_date = ?, contact_status = ?
                        WHERE id = ?
                    """, (notes, return_date, contact_status, lead_id))

                # 2. Atualizar na tabela leads_quentes (filtrando por user_id se fornecido)
                if user_id is not None:
                    if email_sent_at and vision_image_url:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?, vision_image_url = ?
                            WHERE id = ? AND user_id = ?
                        """, (notes, return_date, contact_status, email_sent_at, vision_image_url, lead_id, user_id))
                    elif email_sent_at:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?
                            WHERE id = ? AND user_id = ?
                        """, (notes, return_date, contact_status, email_sent_at, lead_id, user_id))
                    elif vision_image_url:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, vision_image_url = ?
                            WHERE id = ? AND user_id = ?
                        """, (notes, return_date, contact_status, vision_image_url, lead_id, user_id))
                    else:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?
                            WHERE id = ? AND user_id = ?
                        """, (notes, return_date, contact_status, lead_id, user_id))
                else:
                    # Caso não passe user_id, atualiza para todos (fallback)
                    if email_sent_at and vision_image_url:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?, vision_image_url = ?
                            WHERE id = ?
                        """, (notes, return_date, contact_status, email_sent_at, vision_image_url, lead_id))
                    elif email_sent_at:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?
                            WHERE id = ?
                        """, (notes, return_date, contact_status, email_sent_at, lead_id))
                    elif vision_image_url:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, vision_image_url = ?
                            WHERE id = ?
                        """, (notes, return_date, contact_status, vision_image_url, lead_id))
                    else:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?
                            WHERE id = ?
                        """, (notes, return_date, contact_status, lead_id))
                
                conn.commit()
            logger.info(f"DB: Interação comercial salva para o lead {lead_id} | Status: {contact_status} | User: {user_id}")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao salvar interação para o lead {lead_id}: {e}")
            return False

    def toggle_favorite(self, lead_id, is_favorite, user_id=1):
        try:
            fav_value = 1 if is_favorite else 0
            with self._get_connection() as conn:
                # Se for favoritado, copiar para a tabela blindada com user_id
                if fav_value == 1:
                    # VERIFICAÇÃO DE EXCLUSIVIDADE: se já está favoritado por outro usuário
                    if self.is_postgres:
                        cur = conn.cursor()
                        cur.execute("SELECT user_id FROM leads_quentes WHERE id = %s AND user_id != %s", (lead_id, user_id))
                        other = cur.fetchone()
                    else:
                        other = conn.execute("SELECT user_id FROM leads_quentes WHERE id = ? AND user_id != ?", (lead_id, user_id)).fetchone()
                    
                    if other:
                        other_uid = other[0]
                        if self.is_postgres:
                            cur.execute("SELECT name, email FROM users WHERE id = %s", (other_uid,))
                            u_info = cur.fetchone()
                        else:
                            u_info = conn.execute("SELECT name, email FROM users WHERE id = ?", (other_uid,)).fetchone()
                        
                        name = u_info[0] if u_info else "Outro vendedor"
                        email = u_info[1] if u_info else ""
                        logger.warning(f"DB: Falha ao favoritar lead {lead_id}: Já reservado por {name} ({email})")
                        raise ValueError(f"Este lead já foi reservado/favoritado por {name} ({email}).")

                    if self.is_postgres:
                        from psycopg2.extras import RealDictCursor
                        cur = conn.cursor(cursor_factory=RealDictCursor)
                        cur.execute("SELECT * FROM leads WHERE id = %s", (lead_id,))
                        row = cur.fetchone()
                        row_dict = dict(row) if row else None
                    else:
                        conn.row_factory = sqlite3.Row
                        row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
                        row_dict = dict(row) if row else None
                        
                    if row_dict:
                        # Tratar campos JSON para o formato python do upsert_lead
                        try:
                            row_dict['vision_analysis'] = json.loads(row_dict.pop('vision_analysis_json') or '{}')
                            row_dict['market'] = json.loads(row_dict.pop('market_json') or '{}')
                            row_dict['valuation'] = json.loads(row_dict.pop('valuation_json') or '{}')
                            row_dict['financial_health'] = json.loads(row_dict.pop('financial_health_json') or '{}')
                            row_dict['demand'] = json.loads(row_dict.pop('demand_json') or '{}')
                            row_dict['coords'] = {'lat': row_dict.get('lat') or 0, 'lng': row_dict.get('lng') or 0}
                            row_dict['is_favorite'] = True
                        except Exception as je:
                            logger.warning(f"DB: Erro ao tratar JSON no toggle_favorite: {je}")
                        
                        # Faz o upsert na tabela blindada leads_quentes passando o user_id
                        self.upsert_lead(row_dict, table="leads_quentes", user_id=user_id)
                else:
                    # Se desfavoritado, deletar fisicamente de leads_quentes para o user_id específico
                    self._run_query(conn, "DELETE FROM leads_quentes WHERE id = ? AND user_id = ?", (lead_id, user_id))
                
                conn.commit()
            logger.info(f"DB: Favorito alterado para {fav_value} no lead {lead_id} para o usuário {user_id}")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao alternar favorito para o lead {lead_id} (user {user_id}): {e}")
            return False

    def upsert_lead(self, lead_data, table="leads", user_id=None):
        """Insere ou atualiza um lead no banco de dados (v8.0 Postgres/SQLite com isolamento de usuários)."""
        try:
            lead_id = lead_data.get('id') or lead_data['name'].lower().replace(" ", "_").replace("/", "-")
            
            vision_analysis = json.dumps(lead_data.get('vision_analysis') or {}, ensure_ascii=False)
            market = json.dumps(lead_data.get('market') or {}, ensure_ascii=False)
            valuation = json.dumps(lead_data.get('valuation') or {}, ensure_ascii=False)
            financial = json.dumps(lead_data.get('financial_health') or {}, ensure_ascii=False)
            demand = json.dumps(lead_data.get('demand') or {}, ensure_ascii=False)
            
            coords = lead_data.get('coords') or {}
            lat = coords.get('lat') or lead_data.get('lat') or 0
            lng = coords.get('lng') or lead_data.get('lng') or 0

            vision_path = lead_data.get('vision_image_path')
            satellite_path = lead_data.get('satellite_image_path')
            
            port = "8002"
            if vision_path:
                filename = os.path.basename(vision_path)
                vision_url = f"http://localhost:{port}/api/images/{filename}"
            else:
                vision_url = lead_data.get('vision_image_url')

            fav_status = lead_data.get('is_favorite')
            if fav_status is None:
                fav_status = True if table == "leads_quentes" else False

            with self._get_connection() as conn:
                if table == "leads_quentes":
                    # Tabela blindada precisa de user_id
                    uid = user_id or lead_data.get('user_id')
                    if uid is None:
                        # Obter id de joao.ottopinturas@gmail.com
                        if self.is_postgres:
                            cur = conn.cursor()
                            cur.execute("SELECT id FROM users WHERE email = 'joao.ottopinturas@gmail.com'")
                            uid_row = cur.fetchone()
                        else:
                            uid_row = conn.execute("SELECT id FROM users WHERE email = 'joao.ottopinturas@gmail.com'").fetchone()
                        uid = uid_row[0] if uid_row else 1

                    self._run_query(conn, f"""
                        INSERT INTO leads_quentes (
                            id, user_id, name, address, lat, lng, score, justification, category,
                            responsavel_nome, responsavel_contato,
                            vision_image_path, vision_image_url, satellite_image_path,
                            vision_analysis_json, market_json, valuation_json, financial_health_json,
                            demand_json, source, urgency_score,
                            is_confirmed, email, social_url, booking_url, scanned_at,
                            intencao_ativa, resumo_sinal, link_fonte, score_urgencia, categoria_demanda,
                            pilar, is_favorite, interaction_notes, return_date, contact_status, email_sent_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(id, user_id) DO UPDATE SET
                            name=excluded.name, address=excluded.address, lat=excluded.lat, lng=excluded.lng,
                            score=excluded.score, justification=excluded.justification, category=excluded.category,
                            responsavel_nome=excluded.responsavel_nome, responsavel_contato=excluded.responsavel_contato,
                            vision_image_path=excluded.vision_image_path, vision_image_url=excluded.vision_image_url,
                            satellite_image_path=excluded.satellite_image_path,
                            vision_analysis_json=excluded.vision_analysis_json, market_json=excluded.market_json,
                            valuation_json=excluded.valuation_json, financial_health_json=excluded.financial_health_json,
                            demand_json=excluded.demand_json, source=excluded.source, urgency_score=excluded.urgency_score,
                            is_confirmed=excluded.is_confirmed, email=excluded.email, social_url=excluded.social_url, 
                            booking_url=excluded.booking_url, scanned_at=excluded.scanned_at,
                            intencao_ativa=excluded.intencao_ativa, resumo_sinal=excluded.resumo_sinal,
                            link_fonte=excluded.link_fonte, score_urgencia=excluded.score_urgencia,
                            categoria_demanda=excluded.categoria_demanda, pilar=excluded.pilar, is_favorite=excluded.is_favorite,
                            interaction_notes=excluded.interaction_notes, return_date=excluded.return_date,
                            contact_status=excluded.contact_status, email_sent_at=excluded.email_sent_at
                    """, (
                        lead_id, uid, lead_data['name'], lead_data['address'], lat, lng,
                        lead_data.get('score', 0), lead_data.get('justification', ''), lead_data.get('category', ''),
                        lead_data.get('responsavel_nome', ''), lead_data.get('responsavel_contato') or lead_data.get('whatsapp') or lead_data.get('phone', 'N/D'),
                        vision_path, vision_url, satellite_path, vision_analysis,
                        market, valuation, financial,
                        demand, lead_data.get('source', 'Radar'), lead_data.get('urgency_score', 0),
                        lead_data.get('is_confirmed', False), lead_data.get('email', 'N/D'), 
                        lead_data.get('social_url', 'N/D'), lead_data.get('booking_url', 'N/D'), lead_data.get('scanned_at'),
                        bool(lead_data.get('intencao_ativa', False)),
                        lead_data.get('resumo_sinal', 'N/D'), lead_data.get('link_fonte', 'N/D'), 
                        lead_data.get('score_urgencia', 0), lead_data.get('categoria_demanda', 'nenhuma'),
                        lead_data.get('pilar', 'A'), True if fav_status else False,
                        lead_data.get('interaction_notes', ''), lead_data.get('return_date', ''),
                        lead_data.get('contact_status', 'Aguardando Abordagem'), lead_data.get('email_sent_at')
                    ))
                else:
                    # Tabela leads geral
                    self._run_query(conn, f"""
                        INSERT INTO leads (
                            id, name, address, lat, lng, score, justification, category,
                            responsavel_nome, responsavel_contato,
                            vision_image_path, vision_image_url, satellite_image_path,
                            vision_analysis_json, market_json, valuation_json, financial_health_json,
                            demand_json, source, urgency_score,
                            is_confirmed, email, social_url, booking_url, scanned_at,
                            intencao_ativa, resumo_sinal, link_fonte, score_urgencia, categoria_demanda,
                            pilar, is_favorite
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(id) DO UPDATE SET
                            name=excluded.name, address=excluded.address, lat=excluded.lat, lng=excluded.lng,
                            score=excluded.score, justification=excluded.justification, category=excluded.category,
                            responsavel_nome=excluded.responsavel_nome, responsavel_contato=excluded.responsavel_contato,
                            vision_image_path=excluded.vision_image_path, vision_image_url=excluded.vision_image_url,
                            satellite_image_path=excluded.satellite_image_path,
                            vision_analysis_json=excluded.vision_analysis_json, market_json=excluded.market_json,
                            valuation_json=excluded.valuation_json, financial_health_json=excluded.financial_health_json,
                            demand_json=excluded.demand_json, source=excluded.source, urgency_score=excluded.urgency_score,
                            is_confirmed=excluded.is_confirmed, email=excluded.email, social_url=excluded.social_url, 
                            booking_url=excluded.booking_url, scanned_at=excluded.scanned_at,
                            intencao_ativa=excluded.intencao_ativa, resumo_sinal=excluded.resumo_sinal,
                            link_fonte=excluded.link_fonte, score_urgencia=excluded.score_urgencia,
                            categoria_demanda=excluded.categoria_demanda, pilar=excluded.pilar, is_favorite=excluded.is_favorite
                    """, (
                        lead_id, lead_data['name'], lead_data['address'], lat, lng,
                        lead_data.get('score', 0), lead_data.get('justification', ''), lead_data.get('category', ''),
                        lead_data.get('responsavel_nome', ''), lead_data.get('responsavel_contato') or lead_data.get('whatsapp') or lead_data.get('phone', 'N/D'),
                        vision_path, vision_url, satellite_path, vision_analysis,
                        market, valuation, financial,
                        demand, lead_data.get('source', 'Radar'), lead_data.get('urgency_score', 0),
                        lead_data.get('is_confirmed', False), lead_data.get('email', 'N/D'), 
                        lead_data.get('social_url', 'N/D'), lead_data.get('booking_url', 'N/D'), lead_data.get('scanned_at'),
                        bool(lead_data.get('intencao_ativa', False)),
                        lead_data.get('resumo_sinal', 'N/D'), lead_data.get('link_fonte', 'N/D'), 
                        lead_data.get('score_urgencia', 0), lead_data.get('categoria_demanda', 'nenhuma'),
                        lead_data.get('pilar', 'A'), True if fav_status else False
                    ))
                conn.commit()
        except Exception as e:
            logger.error(f"DB: Erro fatal no upsert_lead na tabela {table}: {e}")

    def get_all_leads(self, table="leads", user_id=None):
        try:
            with self._get_connection() as conn:
                if table == "leads" and user_id is not None:
                    # LEFT JOIN com leads_quentes para obter os dados comercializados e favoritos do usuário específico
                    # e outro LEFT JOIN com leads_quentes para obter reservas de terceiros
                    query = """
                        SELECT l.*, 
                               CASE WHEN lq.id IS NOT NULL THEN 1 ELSE 0 END as is_favorite,
                               COALESCE(lq.interaction_notes, l.interaction_notes) as interaction_notes,
                               COALESCE(lq.return_date, l.return_date) as return_date,
                               COALESCE(lq.contact_status, l.contact_status) as contact_status,
                               COALESCE(lq.email_sent_at, l.email_sent_at) as email_sent_at,
                               COALESCE(lq.crm_notes, l.crm_notes) as crm_notes,
                               COALESCE(lq.crm_response, l.crm_response) as crm_response,
                               COALESCE(lq.created_at, l.created_at) as created_at,
                               COALESCE(lq.updated_at, l.updated_at) as updated_at,
                               lq_other.user_id as reserved_by_user_id,
                               u_other.name as reserved_by_name,
                               u_other.email as reserved_by_email,
                               (SELECT COUNT(*) FROM lead_messages lm WHERE lm.lead_id = l.id) as has_chat_messages
                        FROM leads l
                        LEFT JOIN leads_quentes lq ON l.id = lq.id AND lq.user_id = ?
                        LEFT JOIN leads_quentes lq_other ON l.id = lq_other.id AND lq_other.user_id != ?
                        LEFT JOIN users u_other ON lq_other.user_id = u_other.id
                        ORDER BY l.score DESC, l.name ASC
                    """
                    params = (user_id, user_id)
                elif table == "leads_quentes" and user_id is not None:
                    query = """
                        SELECT lq.*, 1 as is_favorite,
                               (SELECT COUNT(*) FROM lead_messages lm WHERE lm.lead_id = lq.id) as has_chat_messages
                        FROM leads_quentes lq 
                        WHERE lq.user_id = ? 
                        ORDER BY lq.score DESC, lq.name ASC
                    """
                    params = (user_id,)
                else:
                    query = f"""
                        SELECT *, 
                               (SELECT COUNT(*) FROM lead_messages lm WHERE lm.lead_id = id) as has_chat_messages
                        FROM {table} 
                        ORDER BY score DESC, name ASC
                    """
                    params = ()

                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    query_postgres = query.replace("?", "%s")
                    cur.execute(query_postgres, params)
                    rows = [dict(row) for row in cur.fetchall()]
                else:
                    conn.row_factory = sqlite3.Row
                    rows = conn.execute(query, params).fetchall()
                    rows = [dict(row) for row in rows]
                
                leads = []
                for row in rows:
                    lead = row
                    try:
                        lead['vision_analysis'] = json.loads(lead.pop('vision_analysis_json') or '{}')
                        lead['market'] = json.loads(lead.pop('market_json') or '{}')
                        lead['valuation'] = json.loads(lead.pop('valuation_json') or '{}')
                        lead['financial_health'] = json.loads(lead.pop('financial_health_json') or '{}')
                        lead['demand'] = json.loads(lead.pop('demand_json') or '{}')
                        
                        if not isinstance(lead['vision_analysis'], dict): lead['vision_analysis'] = {}
                        if not isinstance(lead['market'], dict): lead['market'] = {}
                        if not isinstance(lead['valuation'], dict): lead['valuation'] = {}
                        if not isinstance(lead['financial_health'], dict): lead['financial_health'] = {}
                        if not isinstance(lead['demand'], dict): lead['demand'] = {}
                        
                        lead['coords'] = {'lat': lead.pop('lat') or 0, 'lng': lead.pop('lng') or 0}
                    except Exception as je:
                        logger.warning(f"DB: Erro ao parsear JSON do lead {lead.get('name')}: {je}")
                    
                    leads.append(lead)
                return leads
        except Exception as e:
            logger.error(f"DB: Erro ao buscar leads da tabela {table}: {e}")
            return []

    def get_all_leads_quentes(self, user_id=None):
        return self.get_all_leads(table="leads_quentes", user_id=user_id)

    def get_lead_by_id(self, lead_id: str):
        """Retorna os dados completos e decodificados de um lead específico."""
        try:
            with self._get_connection() as conn:
                query = "SELECT * FROM leads WHERE id = ?"
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute("SELECT * FROM leads WHERE id = %s", (lead_id,))
                    row = cur.fetchone()
                    lead = dict(row) if row else None
                else:
                    conn.row_factory = sqlite3.Row
                    row = conn.execute(query, (lead_id,)).fetchone()
                    lead = dict(row) if row else None

                if not lead:
                    return None

                try:
                    lead['vision_analysis'] = json.loads(lead.pop('vision_analysis_json', None) or '{}')
                    lead['market'] = json.loads(lead.pop('market_json', None) or '{}')
                    lead['valuation'] = json.loads(lead.pop('valuation_json', None) or '{}')
                    lead['financial_health'] = json.loads(lead.pop('financial_health_json', None) or '{}')
                    lead['demand'] = json.loads(lead.pop('demand_json', None) or '{}')
                except Exception:
                    pass

                return lead
        except Exception as e:
            logger.error(f"DB: Erro ao buscar lead por id '{lead_id}': {e}")
            return None

    def get_user_by_email(self, email):
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
                    row = cur.fetchone()
                    return dict(row) if row else None
                else:
                    conn.row_factory = sqlite3.Row
                    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"DB: Erro ao buscar usuário por email {email}: {e}")
            return None

    def get_user_by_id(self, user_id):
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
                    row = cur.fetchone()
                    return dict(row) if row else None
                else:
                    conn.row_factory = sqlite3.Row
                    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"DB: Erro ao buscar usuário por id {user_id}: {e}")
            return None

    def get_all_users(self):
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute("SELECT id, email, password, name, role, phone, document, created_at FROM users ORDER BY name ASC")
                    rows = cur.fetchall()
                    return [dict(row) for row in rows]
                else:
                    conn.row_factory = sqlite3.Row
                    rows = conn.execute("SELECT id, email, password, name, role, phone, document, created_at FROM users ORDER BY name ASC").fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"DB: Erro ao listar usuários: {e}")
            return []

    def create_user(self, email, password, name, role, phone=None, document=None):
        try:
            now_str = datetime.now().isoformat()
            with self._get_connection() as conn:
                if self.is_postgres:
                    cur = conn.cursor()
                    cur.execute("""
                        INSERT INTO users (email, password, name, role, phone, document, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        RETURNING id
                    """, (email, password, name, role, phone or '', document or '', now_str))
                    user_id = cur.fetchone()[0]
                else:
                    cursor = conn.execute("""
                        INSERT INTO users (email, password, name, role, phone, document, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (email, password, name, role, phone or '', document or '', now_str))
                    user_id = cursor.lastrowid
                conn.commit()
            logger.info(f"DB: Usuário {email} criado com ID {user_id}")
            return user_id
        except Exception as e:
            logger.error(f"DB: Erro ao criar usuário {email}: {e}")
            return None

    def update_user_profile(self, user_id, name, phone, document, password=None):
        try:
            with self._get_connection() as conn:
                if password:
                    self._run_query(conn, """
                        UPDATE users
                        SET name = ?, phone = ?, document = ?, password = ?
                        WHERE id = ?
                    """, (name, phone or '', document or '', password, user_id))
                else:
                    self._run_query(conn, """
                        UPDATE users
                        SET name = ?, phone = ?, document = ?
                        WHERE id = ?
                    """, (name, phone or '', document or '', user_id))
                conn.commit()
            logger.info(f"DB: Perfil do usuário {user_id} atualizado com sucesso.")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao atualizar perfil do usuário {user_id}: {e}")
            return False

    def delete_user(self, user_id):
        try:
            with self._get_connection() as conn:
                self._run_query(conn, "DELETE FROM users WHERE id = ?", (user_id,))
                conn.commit()
            logger.info(f"DB: Usuário {user_id} removido do sistema.")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao remover usuário {user_id}: {e}")
            return False

    def clear_all_leads(self):
        try:
            with self._get_connection() as conn:
                self._run_query(conn, "DELETE FROM leads")
                conn.commit()
            logger.info("DB: Todos os leads foram removidos com sucesso.")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao limpar leads: {e}")
            return False

    def save_search_history(self, user_id, user_name, user_email, city, pilares, total_leads, leads_a, leads_b, leads_c, leads_json):
        try:
            now_str = datetime.now().isoformat()
            with self._get_connection() as conn:
                self._run_query(conn, """
                    INSERT INTO search_history (user_id, user_name, user_email, city, pilares, total_leads, leads_a, leads_b, leads_c, leads_json, searched_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (user_id, user_name, user_email, city, pilares, total_leads, leads_a, leads_b, leads_c, json.dumps(leads_json, ensure_ascii=False), now_str))
                conn.commit()
            logger.info(f"DB: Histórico salvo para usuário {user_email} — {city} — {total_leads} leads")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao salvar histórico: {e}")
            return False

    def get_search_history(self, user_id=None):
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    if user_id:
                        cur.execute("SELECT * FROM search_history WHERE user_id = %s ORDER BY searched_at DESC LIMIT 50", (user_id,))
                    else:
                        cur.execute("SELECT * FROM search_history ORDER BY searched_at DESC LIMIT 50")
                    rows = [dict(row) for row in cur.fetchall()]
                else:
                    conn.row_factory = sqlite3.Row
                    if user_id:
                        rows = conn.execute("SELECT * FROM search_history WHERE user_id = ? ORDER BY searched_at DESC LIMIT 50", (user_id,)).fetchall()
                    else:
                        rows = conn.execute("SELECT * FROM search_history ORDER BY searched_at DESC LIMIT 50").fetchall()
                    rows = [dict(row) for row in rows]
                
                for row in rows:
                    try:
                        row['leads_json'] = json.loads(row.get('leads_json') or '{}')
                    except:
                        row['leads_json'] = {}
                return rows
        except Exception as e:
            logger.error(f"DB: Erro ao buscar histórico: {e}")
            return []

    def delete_search_history(self, entry_id: int, user_id: int = None) -> bool:
        """Deleta uma entrada do histórico. Admin pode deletar qualquer, user só as próprias."""
        try:
            conn = self._get_connection()
            if user_id:
                conn.execute("DELETE FROM search_history WHERE id = ? AND user_id = ?", (entry_id, user_id))
            else:
                conn.execute("DELETE FROM search_history WHERE id = ?", (entry_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao deletar histórico: {e}")
            return False

    def delete_lead(self, lead_id: str) -> bool:
        """Deleta um lead do banco."""
        try:
            conn = self._get_connection()
            conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao deletar lead: {e}")
            return False

    def update_crm_notes(self, lead_id: str, notes: str, response: str = "", user_id: int = None):
        """Atualiza notas do CRM e resposta do admin em ambas tabelas."""
        try:
            conn = self._get_connection()
            # Sempre salva na tabela leads principal
            conn.execute(
                "UPDATE leads SET crm_notes = ?, crm_response = ? WHERE id = ?",
                (notes, response, lead_id)
            )
            # Salva em TODAS as entradas leads_quentes para este lead
            # (permite que admin responda e vendedor veja na pagina de favoritos)
            conn.execute(
                "UPDATE leads_quentes SET crm_notes = ?, crm_response = ? WHERE id = ?",
                (notes, response, lead_id)
            )
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"DB: Erro ao atualizar CRM: {e}")

    def count_pending_crm(self) -> int:
        """Conta leads com notas pendentes sem resposta (deduplicado entre tabelas)."""
        try:
            conn = self._get_connection()
            cursor = conn.execute(
                """SELECT COUNT(*) FROM (
                    SELECT l.id FROM leads l 
                    WHERE l.crm_notes IS NOT NULL AND l.crm_notes != '' 
                    AND (l.crm_response IS NULL OR l.crm_response = '')
                    UNION
                    SELECT lq.id FROM leads_quentes lq
                    WHERE lq.crm_notes IS NOT NULL AND lq.crm_notes != '' 
                    AND (lq.crm_response IS NULL OR lq.crm_response = '')
                )"""
            )
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except Exception as e:
            return 0

    def get_lead_messages(self, lead_id: str, user_id: int = None):
        """Retorna todas as mensagens de um lead."""
        try:
            conn = self._get_connection()
            if self.is_postgres:
                from psycopg2.extras import RealDictCursor
                cur = conn.cursor(cursor_factory=RealDictCursor)
                cur.execute(
                    "SELECT * FROM lead_messages WHERE lead_id = %s ORDER BY created_at ASC",
                    (lead_id,)
                )
                rows = [dict(row) for row in cur.fetchall()]
            else:
                conn.row_factory = sqlite3.Row
                rows = [dict(r) for r in conn.execute(
                    "SELECT * FROM lead_messages WHERE lead_id = ? ORDER BY created_at ASC",
                    (lead_id,)
                ).fetchall()]
            # Marcar como lidas para o usuario atual
            if user_id is not None:
                if self.is_postgres:
                    cur.execute(
                        "UPDATE lead_messages SET is_read = TRUE WHERE lead_id = %s AND user_id != %s AND is_read = FALSE",
                        (lead_id, user_id)
                    )
                else:
                    conn.execute(
                        "UPDATE lead_messages SET is_read = 1 WHERE lead_id = ? AND user_id != ? AND is_read = 0",
                        (lead_id, user_id)
                    )
                conn.commit()
            conn.close()
            return rows
        except Exception as e:
            logger.error(f"DB: Erro ao buscar mensagens: {e}")
            return []

    def send_lead_message(self, lead_id: str, user_id: int, user_name: str, message: str):
        """Envia uma mensagem no chat do lead."""
        try:
            from datetime import datetime
            conn = self._get_connection()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if self.is_postgres:
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO lead_messages (lead_id, user_id, user_name, message, created_at, is_read) VALUES (%s, %s, %s, %s, %s, FALSE)",
                    (lead_id, user_id, user_name, message, now)
                )
            else:
                conn.execute(
                    "INSERT INTO lead_messages (lead_id, user_id, user_name, message, created_at, is_read) VALUES (?, ?, ?, ?, ?, 0)",
                    (lead_id, user_id, user_name, message, now)
                )
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao enviar mensagem: {e}")
            return False

    def delete_lead_message(self, message_id: int, user_id: int) -> bool:
        """Deleta uma mensagem (somente a propria). Retorna True se deletou."""
        try:
            conn = self._get_connection()
            if self.is_postgres:
                cur = conn.cursor()
                cur.execute("DELETE FROM lead_messages WHERE id = %s AND user_id = %s", (message_id, user_id))
                deleted = cur.rowcount > 0
            else:
                cursor = conn.execute("DELETE FROM lead_messages WHERE id = ? AND user_id = ?", (message_id, user_id))
                deleted = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return deleted
        except Exception as e:
            logger.error(f"DB: Erro ao deletar mensagem: {e}")
            return False

    def count_unread_messages(self, user_id: int, role: str = "vendedor") -> int:
        """Conta mensagens nao lidas para o usuario. Admin conta todas, vendedor so seus leads favoritos."""
        try:
            conn = self._get_connection()
            is_read_filter = "FALSE" if self.is_postgres else "0"
            if role == "admin":
                # Admin vê mensagens de todos os leads
                if self.is_postgres:
                    cur = conn.cursor()
                    cur.execute(
                        f"SELECT COUNT(*) FROM lead_messages WHERE user_id != %s AND is_read = {is_read_filter}",
                        (user_id,)
                    )
                    count = cur.fetchone()[0]
                else:
                    cursor = conn.execute(
                        f"SELECT COUNT(*) FROM lead_messages WHERE user_id != ? AND is_read = {is_read_filter}",
                        (user_id,)
                    )
                    count = cursor.fetchone()[0]
            else:
                # Vendedor so ve mensagens dos seus leads favoritos
                if self.is_postgres:
                    cur = conn.cursor()
                    cur.execute(
                        f"""SELECT COUNT(*) FROM lead_messages m
                           INNER JOIN leads_quentes lq ON m.lead_id = lq.id AND lq.user_id = %s
                           WHERE m.user_id != %s AND m.is_read = {is_read_filter}""",
                        (user_id, user_id)
                    )
                    count = cur.fetchone()[0]
                else:
                    cursor = conn.execute(
                        f"""SELECT COUNT(*) FROM lead_messages m
                           INNER JOIN leads_quentes lq ON m.lead_id = lq.id AND lq.user_id = ?
                           WHERE m.user_id != ? AND m.is_read = {is_read_filter}""",
                        (user_id, user_id)
                    )
                    count = cursor.fetchone()[0]
            conn.close()
            return count
        except Exception as e:
            return 0

    def save_private_demand(self, demand: dict) -> bool:
        """Salva ou atualiza uma demanda privada real (Zero Mock) com latitude e longitude."""
        try:
            with self._get_connection() as conn:
                now_str = datetime.now().isoformat()
                demand_id = demand.get("id") or f"demand_{int(datetime.now().timestamp())}_{hash(demand.get('target_name', '')) % 10000}"
                params = (
                    demand_id,
                    demand.get("title", "Demanda de Pintura"),
                    demand.get("target_name", "Desconhecido"),
                    demand.get("entity_type", "condominio"),
                    demand.get("description", ""),
                    demand.get("city", "São Paulo"),
                    demand.get("neighborhood", ""),
                    demand.get("address", ""),
                    demand.get("phone", ""),
                    demand.get("email", ""),
                    demand.get("source_url", ""),
                    demand.get("urgency", "Alta"),
                    demand.get("score_urgencia", 85),
                    demand.get("verified_at", now_str),
                    now_str,
                    0 if not self.is_postgres else False,
                    demand.get("lat", None),
                    demand.get("lng", None)
                )
                if self.is_postgres:
                    self._run_query(conn, """
                        INSERT INTO private_demands (
                            id, title, target_name, entity_type, description, city, neighborhood,
                            address, phone, email, source_url, urgency, score_urgencia, verified_at, created_at, is_mock, lat, lng
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (id) DO UPDATE SET
                            description = EXCLUDED.description,
                            phone = EXCLUDED.phone,
                            verified_at = EXCLUDED.verified_at,
                            lat = EXCLUDED.lat,
                            lng = EXCLUDED.lng
                    """, params)
                else:
                    self._run_query(conn, """
                        INSERT OR REPLACE INTO private_demands (
                            id, title, target_name, entity_type, description, city, neighborhood,
                            address, phone, email, source_url, urgency, score_urgencia, verified_at, created_at, is_mock, lat, lng
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, params)
                return True
        except Exception as e:
            logger.error(f"DB: Erro ao salvar demanda privada: {e}")
            return False

    def get_private_demands(self, entity_type: str = None, city: str = None, limit: int = 100) -> list:
        """Retorna demandas privadas cadastradas com filtros opcionais, incluindo lat e lng."""
        try:
            with self._get_connection() as conn:
                where_clauses = ["is_mock = 0"] if not self.is_postgres else ["is_mock = FALSE"]
                params = []
                if entity_type and entity_type != 'todos':
                    where_clauses.append("entity_type = %s" if self.is_postgres else "entity_type = ?")
                    params.append(entity_type)
                if city and city != 'todas':
                    where_clauses.append("LOWER(city) LIKE %s" if self.is_postgres else "LOWER(city) LIKE ?")
                    params.append(f"%{city.lower()}%")

                where_sql = " AND ".join(where_clauses)
                query = f"""
                    SELECT id, title, target_name, entity_type, description, city, neighborhood,
                           address, phone, email, source_url, urgency, score_urgencia, verified_at, created_at, is_mock, lat, lng, vision_image_url
                    FROM private_demands
                    WHERE {where_sql}
                    ORDER BY score_urgencia DESC, created_at DESC
                    LIMIT {limit}
                """
                if self.is_postgres:
                    cur = conn.cursor()
                    cur.execute(query, tuple(params))
                    rows = cur.fetchall()
                else:
                    rows = conn.execute(query, tuple(params)).fetchall()

                demands = []
                for r in rows:
                    demands.append({
                        "id": r[0],
                        "title": r[1],
                        "target_name": r[2],
                        "entity_type": r[3],
                        "description": r[4],
                        "city": r[5],
                        "neighborhood": r[6],
                        "address": r[7],
                        "phone": r[8],
                        "email": r[9],
                        "source_url": r[10],
                        "urgency": r[11],
                        "score_urgencia": r[12],
                        "verified_at": r[13],
                        "created_at": r[14],
                        "is_mock": False,
                        "lat": r[16] if len(r) > 16 else None,
                        "lng": r[17] if len(r) > 17 else None,
                        "vision_image_url": r[18] if len(r) > 18 else None
                    })
                return demands
        except Exception as e:
            logger.error(f"DB: Erro ao listar demandas privadas: {e}")
            return []

    def delete_private_demand(self, demand_id: str) -> bool:
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    self._run_query(conn, "DELETE FROM private_demands WHERE id = %s", (demand_id,))
                else:
                    self._run_query(conn, "DELETE FROM private_demands WHERE id = ?", (demand_id,))
                return True
        except Exception as e:
            logger.error(f"DB: Erro ao deletar demanda privada {demand_id}: {e}")
            return False

    def import_from_json(self, json_path):
        if not os.path.exists(json_path):
            return
        logger.info(f"📦 Migrando dados de {json_path} para o Banco de Dados...")
        with open(json_path, 'r', encoding='utf-8') as f:
            leads = json.load(f)
            for l in leads:
                self.upsert_lead(l)
        logger.info(f"✅ Migração concluída: {len(leads)} leads importados.")

    # =========================================================================
    # MULTI-TENANT: REGISTRO, PERSONIFICAÇÃO, BUSCAS E PLANILHA DE OPORTUNIDADES
    # =========================================================================

    def register_user(self, email: str, password: str, name: str, phone: str = "", document: str = "") -> dict:
        email_clean = email.strip().lower()
        existing = self.get_user_by_email(email_clean)
        if existing:
            raise ValueError("E-mail já cadastrado no sistema.")

        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            self._run_query(
                conn,
                """
                INSERT INTO users (email, password, name, role, phone, document, created_at)
                VALUES (?, ?, ?, 'user', ?, ?, ?)
                """,
                (email_clean, password.strip(), name.strip(), phone.strip(), document.strip(), now_str),
            )
            conn.commit()
        user = self.get_user_by_email(email_clean)
        if user:
            self.upsert_user_profile_settings(user["id"], {"company_name": name.strip(), "cnpj": document.strip()})
        return user

    def get_user_profile_settings(self, user_id: int) -> dict:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT user_id, niche, company_name, cnpj, cnaes, target_ufs,
                           target_cities, capacity_notes, min_margin, preferences_json, updated_at
                    FROM user_profiles
                    WHERE user_id = ?
                    """,
                    (user_id,),
                )
                row = cur.fetchone()
                if not row:
                    return {
                        "user_id": user_id,
                        "niche": "",
                        "company_name": "",
                        "cnpj": "",
                        "cnaes": "",
                        "target_ufs": "BRASIL",
                        "target_cities": "",
                        "capacity_notes": "",
                        "min_margin": 15.0,
                        "preferences": {},
                        "updated_at": None,
                    }
                prefs = {}
                try:
                    prefs = json.loads(row[9] or "{}")
                except Exception:
                    prefs = {}
                return {
                    "user_id": row[0],
                    "niche": row[1] or "",
                    "company_name": row[2] or "",
                    "cnpj": row[3] or "",
                    "cnaes": row[4] or "",
                    "target_ufs": row[5] or "BRASIL",
                    "target_cities": row[6] or "",
                    "capacity_notes": row[7] or "",
                    "min_margin": float(row[8] if row[8] is not None else 15.0),
                    "preferences": prefs,
                    "updated_at": row[10],
                }
        except Exception as e:
            logger.error(f"DB: Erro ao buscar perfil do usuário {user_id}: {e}")
            return {"user_id": user_id, "niche": "", "target_ufs": "BRASIL", "min_margin": 15.0, "preferences": {}}

    def upsert_user_profile_settings(self, user_id: int, data: dict) -> dict:
        current = self.get_user_profile_settings(user_id)
        merged = {
            "niche": data.get("niche", current.get("niche", "")),
            "company_name": data.get("company_name", current.get("company_name", "")),
            "cnpj": data.get("cnpj", current.get("cnpj", "")),
            "cnaes": data.get("cnaes", current.get("cnaes", "")),
            "target_ufs": data.get("target_ufs", current.get("target_ufs", "BRASIL")),
            "target_cities": data.get("target_cities", current.get("target_cities", "")),
            "capacity_notes": data.get("capacity_notes", current.get("capacity_notes", "")),
            "min_margin": float(data.get("min_margin", current.get("min_margin", 15.0)) or 15.0),
            "preferences_json": json.dumps(data.get("preferences", current.get("preferences", {})), ensure_ascii=False),
            "updated_at": datetime.now().isoformat(),
        }
        with self._get_connection() as conn:
            if self.is_postgres:
                self._run_query(
                    conn,
                    """
                    INSERT INTO user_profiles (
                        user_id, niche, company_name, cnpj, cnaes, target_ufs,
                        target_cities, capacity_notes, min_margin, preferences_json, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (user_id) DO UPDATE SET
                        niche = EXCLUDED.niche,
                        company_name = EXCLUDED.company_name,
                        cnpj = EXCLUDED.cnpj,
                        cnaes = EXCLUDED.cnaes,
                        target_ufs = EXCLUDED.target_ufs,
                        target_cities = EXCLUDED.target_cities,
                        capacity_notes = EXCLUDED.capacity_notes,
                        min_margin = EXCLUDED.min_margin,
                        preferences_json = EXCLUDED.preferences_json,
                        updated_at = EXCLUDED.updated_at
                    """,
                    (
                        user_id, merged["niche"], merged["company_name"], merged["cnpj"],
                        merged["cnaes"], merged["target_ufs"], merged["target_cities"],
                        merged["capacity_notes"], merged["min_margin"], merged["preferences_json"],
                        merged["updated_at"],
                    ),
                )
            else:
                self._run_query(
                    conn,
                    """
                    INSERT OR REPLACE INTO user_profiles (
                        user_id, niche, company_name, cnpj, cnaes, target_ufs,
                        target_cities, capacity_notes, min_margin, preferences_json, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        user_id, merged["niche"], merged["company_name"], merged["cnpj"],
                        merged["cnaes"], merged["target_ufs"], merged["target_cities"],
                        merged["capacity_notes"], merged["min_margin"], merged["preferences_json"],
                        merged["updated_at"],
                    ),
                )
            conn.commit()
        return self.get_user_profile_settings(user_id)

    def save_bidding_search(
        self, user_id: int, query: str, niche: str, uf: str, city: str,
        date_from: str, date_to: str, modality: str, total_found: int, results: list
    ) -> int:
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                """
                INSERT INTO bidding_searches (
                    user_id, query, niche, uf, city, date_from, date_to, modality, total_found, results_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id, query, niche, uf, city, date_from, date_to, modality,
                    total_found, json.dumps(results[:30], ensure_ascii=False), now_str,
                ),
            )
            conn.commit()
            return getattr(cur, "lastrowid", 0) or 0

    def get_bidding_searches(self, user_id: int, limit: int = 20) -> list:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    f"""
                    SELECT id, query, niche, uf, city, date_from, date_to, modality, total_found, created_at
                    FROM bidding_searches
                    WHERE user_id = ?
                    ORDER BY id DESC
                    LIMIT {int(limit)}
                    """,
                    (user_id,),
                )
                rows = cur.fetchall()
                return [
                    {
                        "id": r[0],
                        "query": r[1] or "",
                        "niche": r[2] or "",
                        "uf": r[3] or "BRASIL",
                        "city": r[4] or "",
                        "date_from": r[5] or "",
                        "date_to": r[6] or "",
                        "modality": r[7] or "",
                        "total_found": r[8] or 0,
                        "created_at": r[9] or "",
                    }
                    for r in rows
                ]
        except Exception as e:
            logger.error(f"DB: Erro ao listar buscas do usuário {user_id}: {e}")
            return []

    def save_opportunity(self, user_id: int, opp: dict) -> dict:
        pncp_id = str(opp.get("pncp_id") or opp.get("id") or "").strip()
        if not pncp_id:
            raise ValueError("pncp_id obrigatório para salvar oportunidade.")
        row_id = f"{user_id}:{pncp_id}"
        now_str = datetime.now().isoformat()

        links_json = json.dumps(opp.get("edital_links") or opp.get("anexos") or [], ensure_ascii=False)
        dossier_json = json.dumps(opp.get("dossier") or {}, ensure_ascii=False) if opp.get("dossier") else ""

        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                "SELECT created_at, dossier_json, notes, status FROM saved_opportunities WHERE id = ? AND user_id = ?",
                (row_id, user_id),
            )
            existing = cur.fetchone()
            created_at = existing[0] if existing else now_str
            if not dossier_json and existing and existing[1]:
                dossier_json = existing[1]
            notes = opp.get("notes") if opp.get("notes") is not None else (existing[2] if existing else "")
            status = opp.get("status") or (existing[3] if existing else "SALVA")

            params = (
                row_id,
                user_id,
                pncp_id,
                opp.get("orgao", ""),
                opp.get("objeto", ""),
                opp.get("uf", ""),
                opp.get("city", ""),
                opp.get("modality", ""),
                opp.get("edital_number", ""),
                float(opp.get("estimated_value") or 0),
                opp.get("session_date", ""),
                opp.get("publish_date", ""),
                opp.get("pncp_url", ""),
                links_json,
                dossier_json,
                opp.get("laya_status", ""),
                int(opp.get("laya_score") or 0),
                notes,
                status,
                created_at,
                now_str,
            )

            if self.is_postgres:
                self._run_query(
                    conn,
                    """
                    INSERT INTO saved_opportunities (
                        id, user_id, pncp_id, orgao, objeto, uf, city, modality,
                        edital_number, estimated_value, session_date, publish_date,
                        pncp_url, edital_links_json, dossier_json, laya_status, laya_score,
                        notes, status, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (id) DO UPDATE SET
                        orgao = EXCLUDED.orgao,
                        objeto = EXCLUDED.objeto,
                        edital_links_json = EXCLUDED.edital_links_json,
                        dossier_json = EXCLUDED.dossier_json,
                        laya_status = EXCLUDED.laya_status,
                        laya_score = EXCLUDED.laya_score,
                        notes = EXCLUDED.notes,
                        status = EXCLUDED.status,
                        updated_at = EXCLUDED.updated_at
                    """,
                    params,
                )
            else:
                self._run_query(
                    conn,
                    """
                    INSERT OR REPLACE INTO saved_opportunities (
                        id, user_id, pncp_id, orgao, objeto, uf, city, modality,
                        edital_number, estimated_value, session_date, publish_date,
                        pncp_url, edital_links_json, dossier_json, laya_status, laya_score,
                        notes, status, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    params,
                )
            conn.commit()
        return self.get_saved_opportunity_by_id(user_id, pncp_id)

    def get_saved_opportunity_by_id(self, user_id: int, pncp_id: str) -> dict:
        row_id = f"{user_id}:{pncp_id}"
        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                """
                SELECT id, user_id, pncp_id, orgao, objeto, uf, city, modality,
                       edital_number, estimated_value, session_date, publish_date,
                       pncp_url, edital_links_json, dossier_json, laya_status, laya_score,
                       notes, status, created_at, updated_at
                FROM saved_opportunities
                WHERE id = ? AND user_id = ?
                """,
                (row_id, user_id),
            )
            r = cur.fetchone()
            return self._row_to_saved_opp(r) if r else {}

    def get_saved_opportunities(self, user_id: int, limit: int = 200) -> list:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    f"""
                    SELECT id, user_id, pncp_id, orgao, objeto, uf, city, modality,
                           edital_number, estimated_value, session_date, publish_date,
                           pncp_url, edital_links_json, dossier_json, laya_status, laya_score,
                           notes, status, created_at, updated_at
                    FROM saved_opportunities
                    WHERE user_id = ?
                    ORDER BY updated_at DESC
                    LIMIT {int(limit)}
                    """,
                    (user_id,),
                )
                return [self._row_to_saved_opp(r) for r in cur.fetchall()]
        except Exception as e:
            logger.error(f"DB: Erro ao listar oportunidades salvas do usuário {user_id}: {e}")
            return []

    def _row_to_saved_opp(self, r) -> dict:
        try:
            links = json.loads(r[13] or "[]")
        except Exception:
            links = []
        try:
            dossier = json.loads(r[14]) if r[14] else None
        except Exception:
            dossier = None
        return {
            "id": r[0],
            "user_id": r[1],
            "pncp_id": r[2],
            "orgao": r[3] or "",
            "objeto": r[4] or "",
            "uf": r[5] or "",
            "city": r[6] or "",
            "modality": r[7] or "",
            "edital_number": r[8] or "",
            "estimated_value": float(r[9] or 0),
            "session_date": r[10] or "",
            "publish_date": r[11] or "",
            "pncp_url": r[12] or "",
            "edital_links": links,
            "dossier": dossier,
            "laya_status": r[15] or "",
            "laya_score": int(r[16] or 0),
            "notes": r[17] or "",
            "status": r[18] or "SALVA",
            "created_at": r[19] or "",
            "updated_at": r[20] or "",
        }

    def delete_saved_opportunity(self, user_id: int, pncp_id: str) -> bool:
        row_id = pncp_id if ":" in pncp_id else f"{user_id}:{pncp_id}"
        with self._get_connection() as conn:
            self._run_query(
                conn,
                "DELETE FROM saved_opportunities WHERE id = ? AND user_id = ?",
                (row_id, user_id),
            )
            conn.commit()
        return True

    def admin_update_user_password(self, user_id: int, new_password: str) -> bool:
        with self._get_connection() as conn:
            self._run_query(
                conn,
                "UPDATE users SET password = ? WHERE id = ?",
                (new_password.strip(), user_id),
            )
            conn.commit()
        return True

    def get_admin_overview(self) -> dict:
        with self._get_connection() as conn:
            total_users = self._run_query(conn, "SELECT COUNT(*) FROM users").fetchone()[0]
            total_searches = self._run_query(conn, "SELECT COUNT(*) FROM bidding_searches").fetchone()[0]
            total_saved = self._run_query(conn, "SELECT COUNT(*) FROM saved_opportunities").fetchone()[0]
            total_dossiers = self._run_query(
                conn,
                "SELECT COUNT(*) FROM saved_opportunities WHERE dossier_json IS NOT NULL AND dossier_json != ''",
            ).fetchone()[0]
            total_profiles = self._run_query(
                conn,
                "SELECT COUNT(*) FROM user_profiles WHERE niche IS NOT NULL AND niche != ''",
            ).fetchone()[0]

            users_rows = self._run_query(
                conn,
                """
                SELECT u.id, u.email, u.name, u.role, u.phone, u.document, u.created_at,
                       COALESCE(p.niche, ''), COALESCE(p.company_name, ''), COALESCE(p.target_ufs, 'BRASIL')
                FROM users u
                LEFT JOIN user_profiles p ON p.user_id = u.id
                ORDER BY u.id DESC
                """,
            ).fetchall()

            users_list = []
            for r in users_rows:
                uid = r[0]
                s_cnt = self._run_query(conn, "SELECT COUNT(*) FROM bidding_searches WHERE user_id = ?", (uid,)).fetchone()[0]
                o_cnt = self._run_query(conn, "SELECT COUNT(*) FROM saved_opportunities WHERE user_id = ?", (uid,)).fetchone()[0]
                users_list.append({
                    "id": uid,
                    "email": r[1],
                    "name": r[2],
                    "role": r[3],
                    "phone": r[4] or "",
                    "document": r[5] or "",
                    "created_at": r[6] or "",
                    "niche": r[7] or "",
                    "company_name": r[8] or "",
                    "target_ufs": r[9] or "BRASIL",
                    "searches_count": s_cnt,
                    "saved_count": o_cnt,
                })

            recent_rows = self._run_query(
                conn,
                """
                SELECT b.id, b.user_id, COALESCE(u.email, ''), b.query, b.uf, b.city, b.total_found, b.created_at
                FROM bidding_searches b
                LEFT JOIN users u ON u.id = b.user_id
                ORDER BY b.id DESC
                LIMIT 25
                """,
            ).fetchall()

            recent_searches = [
                {
                    "id": r[0],
                    "user_id": r[1],
                    "user_email": r[2],
                    "query": r[3] or "",
                    "uf": r[4] or "BRASIL",
                    "city": r[5] or "",
                    "total_found": r[6] or 0,
                    "created_at": r[7] or "",
                }
                for r in recent_rows
            ]

        return {
            "stats": {
                "total_users": total_users,
                "total_searches": total_searches,
                "total_saved": total_saved,
                "total_dossiers": total_dossiers,
                "total_profiles": total_profiles,
            },
            "system": {
                "database": "Turso (LibSQL Cloud)" if is_turso_configured() else ("PostgreSQL" if self.is_postgres else "SQLite Local"),
                "deepseek_configured": bool(os.getenv("DEEPSEEK_API_KEY", "").strip() and "sua_chave" not in os.getenv("DEEPSEEK_API_KEY", "").lower()),
                "playwright_enabled": os.getenv("ENABLE_PLAYWRIGHT", "false").lower() == "true",
            },
            "users": users_list,
            "recent_searches": recent_searches,
        }

if __name__ == "__main__":
    db = Database()
