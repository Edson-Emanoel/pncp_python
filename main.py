import requests
import mysql.connector
import time
import sys

def extrair_dados_estavel():
    config = {
        'host': 'localhost',
        'user': 'root',
        'password': '',
        'port': '3306',
        'charset': 'utf8mb4'
    }

    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        cursor.execute("CREATE DATABASE IF NOT EXISTS pncp_db")
        cursor.execute("USE pncp_db")
        
        # Tabela completa (mesma estrutura anterior)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS atas_completo (
                id_interno INT PRIMARY KEY AUTO_INCREMENT,
                numeroControlePNCPAta VARCHAR(100),
                numeroAtaRegistroPreco VARCHAR(100),
                anoAta INT,
                numeroControlePNCPCompra VARCHAR(100),
                cancelado BOOLEAN,
                dataCancelamento DATE,
                dataAssinatura DATE,
                vigenciaInicio DATE,
                vigenciaFim DATE,
                dataPublicacaoPncp DATE,
                dataInclusao DATE,
                dataAtualizacao DATE,
                dataAtualizacaoGlobal DATE,
                usuario VARCHAR(255),
                objetoContratacao TEXT,
                cnpjOrgao VARCHAR(20),
                nomeOrgao VARCHAR(255),
                cnpjOrgaoSubrogado VARCHAR(20),
                nomeOrgaoSubrogado VARCHAR(255),
                codigoUnidadeOrgao VARCHAR(50),
                nomeUnidadeOrgao VARCHAR(255),
                codigoUnidadeOrgaoSubrogado VARCHAR(50),
                nomeUnidadeOrgaoSubrogado VARCHAR(255)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        pagina = 1
        tamanho_pagina = 200 # Reduzido para evitar timeout
        total_processado = 0
        
        while True:
            url = f"https://pncp.gov.br/api/consulta/v1/atas?dataInicial=20260101&dataFinal=20260120&pagina={pagina}&tamanho={tamanho_pagina}"
            
            try:
                # Aumentamos o timeout para 60 segundos
                response = requests.get(url, timeout=60)
                response.raise_for_status()
                dados_api = response.json()
            except requests.exceptions.Timeout:
                print(f"\n[Aviso] Timeout na página {pagina}. Tentando novamente em 5 segundos...")
                time.sleep(5)
                continue # Tenta a mesma página de novo
            
            total_paginas = dados_api.get('totalPaginas', 1)
            atas = dados_api.get('data', [])

            if not atas:
                break

            sql_insert = """
                INSERT INTO atas_completo (
                    numeroControlePNCPAta, numeroAtaRegistroPreco, anoAta, numeroControlePNCPCompra,
                    cancelado, dataCancelamento, dataAssinatura, vigenciaInicio, vigenciaFim,
                    dataPublicacaoPncp, dataInclusao, dataAtualizacao, dataAtualizacaoGlobal,
                    usuario, objetoContratacao, cnpjOrgao, nomeOrgao, cnpjOrgaoSubrogado,
                    nomeOrgaoSubrogado, codigoUnidadeOrgao, nomeUnidadeOrgao, 
                    codigoUnidadeOrgaoSubrogado, nomeUnidadeOrgaoSubrogado
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            for ata in atas:
                valores = (
                    ata.get('numeroControlePNCPAta'), ata.get('numeroAtaRegistroPreco'),
                    ata.get('anoAta'), ata.get('numeroControlePNCPCompra'),
                    ata.get('cancelado'), ata.get('dataCancelamento'),
                    ata.get('dataAssinatura'), ata.get('vigenciaInicio'),
                    ata.get('vigenciaFim'), ata.get('dataPublicacaoPncp'),
                    ata.get('dataInclusao'), ata.get('dataAtualizacao'),
                    ata.get('dataAtualizacaoGlobal'), ata.get('usuario'),
                    ata.get('objetoContratacao'), ata.get('cnpjOrgao'),
                    ata.get('nomeOrgao'), ata.get('cnpjOrgaoSubrogado'),
                    ata.get('nomeOrgaoSubrogado'), ata.get('codigoUnidadeOrgao'),
                    ata.get('nomeUnidadeOrgao'), ata.get('codigoUnidadeOrgaoSubrogado'),
                    ata.get('nomeUnidadeOrgaoSubrogado')
                )
                cursor.execute(sql_insert, valores)
            
            conn.commit()
            total_processado += len(atas)
            
            percentual = (pagina / total_paginas) * 100
            sys.stdout.write(f"\rProgresso: {percentual:.2f}% | Página: {pagina}/{total_paginas} | Total: {total_processado}")
            sys.stdout.flush()
            
            if pagina >= total_paginas:
                break
            
            pagina += 1
            time.sleep(0.5) # Pausa amigável para a API

        print(f"\n\nConcluído! {total_processado} registros salvos.")

    except Exception as e:
        print(f"\nErro crítico: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    extrair_dados_estavel()