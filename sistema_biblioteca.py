# sistema_biblioteca.py
import mysql.connector3
from mysql.connector import Error
from config import DB_CONFIG

class SistemaBiblioteca:
    def __init__(self):
        # Usar configurações centralizadas em config.py
        self.config = DB_CONFIG
    
    def conectar(self):
        """Estabelecer conexão com o banco de dados"""
        try:
            conexao = mysql.connector.connect(**self.config)
            return conexao
        except Error as e:
            print(f"❌ Erro na conexão: {e}")
            return None
    
    def criar_tabela(self):
        """Garantir que a tabela existe"""
        conexao = self.conectar()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS livro (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        isbn VARCHAR(13) NOT NULL UNIQUE,
                        titulo VARCHAR(200) NOT NULL,
                        autor VARCHAR(100) NOT NULL,
                        categoria VARCHAR(50),
                        ano_publicacao INT,
                        disponivel BOOLEAN DEFAULT TRUE,
                        data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conexao.commit()
                print("✅ Tabela 'livro' verificada/criada com sucesso!")
            except Error as e:
                print(f"❌ Erro ao criar tabela: {e}")
            finally:
                cursor.close()
                conexao.close()
    
    def cadastrar_livro(self):
        """Cadastrar novo livro"""
        print("\n📚 CADASTRAR NOVO LIVRO")
        print("-" * 30)
        
        isbn = input("ISBN (13 dígitos): ").strip()
        titulo = input("Título: ").strip()
        autor = input("Autor: ").strip()
        categoria = input("Categoria: ").strip()
        
        try:
            ano = int(input("Ano de publicação: "))
        except ValueError:
            print("❌ Ano deve ser um número!")
            return
        
        conexao = self.conectar()
        if conexao:
            try:
                cursor = conexao.cursor()
                query = '''
                    INSERT INTO livro (isbn, titulo, autor, categoria, ano_publicacao)
                    VALUES (%s, %s, %s, %s, %s)
                '''
                cursor.execute(query, (isbn, titulo, autor, categoria, ano))
                conexao.commit()
                print(f"✅ Livro '{titulo}' cadastrado com sucesso!")
            except Error as e:
                print(f"❌ Erro ao cadastrar livro: {e}")
            finally:
                cursor.close()
                conexao.close()
    
    def listar_livros(self):
        """Listar todos os livros"""
        conexao = self.conectar()
        if conexao:
            try:
                # Usar cursor com dicionários para acessar colunas por nome
                cursor = conexao.cursor(dictionary=True)
                cursor.execute('''
                    SELECT isbn, titulo, autor, categoria, ano_publicacao, disponivel
                    FROM livro 
                    ORDER BY titulo
                ''')

                livros = cursor.fetchall()
                
                print("\n" + "="*100)
                print("📖 ACERVO DA BIBLIOTECA")
                print("="*100)
                print(f"{'ISBN':<14} {'Título':<25} {'Autor':<20} {'Categoria':<20} {'Ano':<6} {'Status'}")
                print("-"*100)
                
                for livro in livros:
                    status = "✅ Disponível" if livro['disponivel'] else "❌ Emprestado"
                    print(f"{livro['isbn']:<14} {livro['titulo']:<25} {livro['autor']:<20} {livro['categoria']:<20} {livro['ano_publicacao']:<6} {status}")
                
                print(f"\n📊 Total de livros: {len(livros)}")
                return livros
            except Error as e:
                print(f"❌ Erro ao listar livros: {e}")
                return []
            finally:
                cursor.close()
                conexao.close()
    
    def buscar_livro(self):
        """Buscar livro por ISBN ou título"""
        print("\n🔍 BUSCAR LIVRO")
        print("-" * 20)
        termo = input("Digite ISBN ou parte do título: ").strip()
        
        conexao = self.conectar()
        if conexao:
            try:
                cursor = conexao.cursor(dictionary=True)
                query = '''
                    SELECT * FROM livro 
                    WHERE isbn LIKE %s OR titulo LIKE %s
                '''
                cursor.execute(query, (f'%{termo}%', f'%{termo}%'))
                livros = cursor.fetchall()
                
                if livros:
                    print("\n📚 LIVROS ENCONTRADOS:")
                    print("-" * 80)
                    for livro in livros:
                        status = "Disponível" if livro['disponivel'] else "Emprestado"
                        print(f"ISBN: {livro['isbn']}")
                        print(f"Título: {livro['titulo']}")
                        print(f"Autor: {livro['autor']}")
                        print(f"Categoria: {livro['categoria']}")
                        print(f"Ano: {livro['ano_publicacao']}")
                        print(f"Status: {status}")
                        print("-" * 40)
                else:
                    print("❌ Nenhum livro encontrado!")
                
                return livros
            except Error as e:
                print(f"❌ Erro na busca: {e}")
                return []
            finally:
                cursor.close()
                conexao.close()
    
    def emprestar_livro(self):
        """Emprestar um livro"""
        print("\n📖 EMPRESTAR LIVRO")
        print("-" * 20)
        isbn = input("ISBN do livro a emprestar: ").strip()
        
        conexao = self.conectar()
        if conexao:
            try:
                cursor = conexao.cursor(dictionary=True)

                # Verificar se existe e está disponível
                cursor.execute('SELECT disponivel FROM livro WHERE isbn = %s', (isbn,))
                resultado = cursor.fetchone()

                if not resultado:
                    print("❌ Livro não encontrado!")
                    return

                if not resultado['disponivel']:
                    print("❌ Livro já está emprestado!")
                    return

                # Atualizar status
                # usar cursor padrão para executar UPDATE é suficiente
                cursor_upd = conexao.cursor()
                cursor_upd.execute('UPDATE livro SET disponivel = FALSE WHERE isbn = %s', (isbn,))
                conexao.commit()
                cursor_upd.close()
                print("✅ Livro emprestado com sucesso!")
                
            except Error as e:
                print(f"❌ Erro ao emprestar livro: {e}")
            finally:
                cursor.close()
                conexao.close()
    
    def devolver_livro(self):
        """Devolver um livro"""
        print("\n📗 DEVOLVER LIVRO")
        print("-" * 20)
        isbn = input("ISBN do livro a devolver: ").strip()
        
        conexao = self.conectar()
        if conexao:
            try:
                cursor = conexao.cursor(dictionary=True)

                # Verificar se existe e está emprestado
                cursor.execute('SELECT disponivel FROM livro WHERE isbn = %s', (isbn,))
                resultado = cursor.fetchone()

                if not resultado:
                    print("❌ Livro não encontrado!")
                    return

                if resultado['disponivel']:
                    print("❌ Livro já está disponível!")
                    return

                # Atualizar status
                cursor_upd = conexao.cursor()
                cursor_upd.execute('UPDATE livro SET disponivel = TRUE WHERE isbn = %s', (isbn,))
                conexao.commit()
                cursor_upd.close()
                print("✅ Livro devolvido com sucesso!")
                
            except Error as e:
                print(f"❌ Erro ao devolver livro: {e}")
            finally:
                cursor.close()
                conexao.close()
    
    def relatorio_acervo(self):
        """Gerar relatório do acervo"""
        conexao = self.conectar()
        if conexao:
            try:
                cursor = conexao.cursor()
                
                # Estatísticas
                cursor.execute('SELECT COUNT(*) FROM livro')
                total_livros = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM livro WHERE disponivel = TRUE')
                livros_disponiveis = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(DISTINCT categoria) FROM livro')
                total_categorias = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(DISTINCT autor) FROM livro')
                total_autores = cursor.fetchone()[0]
                
                print("\n" + "="*50)
                print("📊 RELATÓRIO DO ACERVO")
                print("="*50)
                print(f"Total de livros: {total_livros}")
                print(f"Livros disponíveis: {livros_disponiveis}")
                print(f"Livros emprestados: {total_livros - livros_disponiveis}")
                print(f"Categorias diferentes: {total_categorias}")
                print(f"Autores diferentes: {total_autores}")
                print("="*50)
                
            except Error as e:
                print(f"❌ Erro ao gerar relatório: {e}")
            finally:
                cursor.close()
                conexao.close()

def menu_principal():
    """Menu principal do sistema"""
    sistema = SistemaBiblioteca()
    
    # Garantir que a tabela existe
    sistema.criar_tabela()
    
    while True:
        print("\n" + "="*50)
        print("🏛️  SISTEMA DE GERENCIAMENTO DE BIBLIOTECA")
        print("="*50)
        print("1. 📚 Cadastrar Livro")
        print("2. 📖 Listar Todos os Livros")
        print("3. 🔍 Buscar Livro")
        print("4. 📖 Emprestar Livro")
        print("5. 📗 Devolver Livro")
        print("6. 📊 Relatório do Acervo")
        print("0. 🚪 Sair")
        print("-"*50)
        
        opcao = input("Escolha uma opção: ").strip()
        
        if opcao == "1":
            sistema.cadastrar_livro()
        elif opcao == "2":
            sistema.listar_livros()
        elif opcao == "3":
            sistema.buscar_livro()
        elif opcao == "4":
            sistema.emprestar_livro()
        elif opcao == "5":
            sistema.devolver_livro()
        elif opcao == "6":
            sistema.relatorio_acervo()
        elif opcao == "0":
            print("👋 Saindo do sistema... Até logo!")
            break
        else:
            print("❌ Opção inválida! Tente novamente.")
        
        input("\n⏎ Pressione Enter para continuar...")

if __name__ == "__main__":
    menu_principal()