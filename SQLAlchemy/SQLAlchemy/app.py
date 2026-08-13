from flask import Flask, request, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy

sistema = Flask(__name__)

sistema.config['SECRET_KEY'] = 'minhachavesecretaesupersegura'
sistema.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///meubanco.db'

banco = SQLAlchemy(sistema)


class Estudante(banco.Model):
    __tablename__ = 'alunos'

    codigo = banco.Column("id", banco.Integer, primary_key=True)
    nome_completo = banco.Column("nome", banco.String(100), nullable=False)
    media = banco.Column("nota", banco.Float, nullable=True)
    comentario = banco.Column("observacao", banco.String(100), nullable=False)


with sistema.app_context():
    banco.create_all()


@sistema.route('/')
def inicio():
    lista_estudantes = Estudante.query.all()
    return render_template('index.html', estudantes=lista_estudantes)


@sistema.route('/insere', methods=['GET', 'POST'])
def cadastrar_estudante():

    if request.method == 'POST':

        novo_estudante = Estudante(
            nome_completo=request.form.get('nome'),
            media=float(request.form.get('nota')),
            comentario=request.form.get('observacao')
        )

        banco.session.add(novo_estudante)
        banco.session.commit()

        return redirect(url_for('inicio'))

    return render_template('formulario_insere.html')


@sistema.route('/deleta/<int:codigo>', methods=['POST'])
def remover_estudante(codigo):

    estudante = Estudante.query.get_or_404(codigo)

    try:
        banco.session.delete(estudante)
        banco.session.commit()

    except Exception as erro:
        banco.session.rollback()
        return f"Erro ao excluir estudante: {erro}", 400

    return redirect(url_for('inicio'))


@sistema.route('/editar/<int:codigo>', methods=['GET', 'POST'])
def atualizar_estudante(codigo):

    estudante = Estudante.query.get_or_404(codigo)

    if request.method == 'POST':

        estudante.nome_completo = request.form.get('nome')
        estudante.comentario = request.form.get('observacao')

        try:
            estudante.media = float(request.form.get('nota', 0))
        except (ValueError, TypeError):
            estudante.media = 0.0

        try:
            banco.session.commit()
            return redirect(url_for('inicio'))

        except Exception as erro:
            banco.session.rollback()
            return f"Erro ao atualizar estudante: {erro}", 400

    return render_template(
        'formulario_editar.html',
        estudante=estudante
    )


if __name__ == '__main__':
    sistema.run(debug=True)