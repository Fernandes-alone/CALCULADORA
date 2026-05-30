import ast
import operator
import tkinter as tk
from tkinter import messagebox


class AvaliadorSeguro(ast.NodeVisitor):
    """Avalia apenas operacoes matematicas simples, sem usar eval."""

    OPERADORES = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def visit_Expression(self, node):
        return self.visit(node.body)

    def visit_BinOp(self, node):
        operador = type(node.op)
        if operador not in self.OPERADORES:
            raise ValueError("Operacao nao permitida")

        esquerda = self.visit(node.left)
        direita = self.visit(node.right)
        return self.OPERADORES[operador](esquerda, direita)

    def visit_UnaryOp(self, node):
        operador = type(node.op)
        if operador not in self.OPERADORES:
            raise ValueError("Operacao nao permitida")

        return self.OPERADORES[operador](self.visit(node.operand))

    def visit_Constant(self, node):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Valor invalido")

    def generic_visit(self, node):
        raise ValueError("Expressao invalida")


class Calculadora:
    def __init__(self):
        self.janela = tk.Tk()
        self.janela.title("Calculadora Melhorada")
        self.janela.geometry("380x560")
        self.janela.resizable(False, False)
        self.janela.configure(bg="#111827")

        self.expressao = tk.StringVar(value="")
        self._criar_interface()
        self._configurar_teclado()

    def _criar_interface(self):
        titulo = tk.Label(
            self.janela,
            text="Calculadora",
            font=("Segoe UI", 20, "bold"),
            bg="#111827",
            fg="#f9fafb",
        )
        titulo.pack(pady=(18, 8))

        campo = tk.Entry(
            self.janela,
            textvariable=self.expressao,
            font=("Segoe UI", 28),
            bd=0,
            relief=tk.FLAT,
            justify="right",
            bg="#f9fafb",
            fg="#111827",
            insertbackground="#111827",
        )
        campo.pack(fill=tk.BOTH, padx=18, ipady=18, pady=(0, 18))
        campo.focus()

        frame = tk.Frame(self.janela, bg="#111827")
        frame.pack(fill=tk.BOTH, expand=True, padx=18, pady=(0, 18))

        botoes = [
            ("C", 0, 0, "danger"), ("DEL", 0, 1, "warning"), ("%", 0, 2, "operator"), ("/", 0, 3, "operator"),
            ("7", 1, 0, "number"), ("8", 1, 1, "number"), ("9", 1, 2, "number"), ("*", 1, 3, "operator"),
            ("4", 2, 0, "number"), ("5", 2, 1, "number"), ("6", 2, 2, "number"), ("-", 2, 3, "operator"),
            ("1", 3, 0, "number"), ("2", 3, 1, "number"), ("3", 3, 2, "number"), ("+", 3, 3, "operator"),
            ("0", 4, 0, "number"), (".", 4, 1, "number"), ("**", 4, 2, "operator"), ("=", 4, 3, "equal"),
        ]

        for linha in range(5):
            frame.rowconfigure(linha, weight=1)
        for coluna in range(4):
            frame.columnconfigure(coluna, weight=1)

        for texto, linha, coluna, tipo in botoes:
            botao = tk.Button(
                frame,
                text=texto,
                font=("Segoe UI", 15, "bold"),
                bd=0,
                activeforeground="#ffffff",
                bg=self._cor_botao(tipo),
                fg="#ffffff",
                activebackground=self._cor_ativa(tipo),
                command=lambda valor=texto: self._acao(valor),
            )
            botao.grid(row=linha, column=coluna, sticky="nsew", padx=5, pady=5)

    def _cor_botao(self, tipo):
        cores = {
            "number": "#374151",
            "operator": "#2563eb",
            "equal": "#16a34a",
            "danger": "#dc2626",
            "warning": "#f59e0b",
        }
        return cores[tipo]

    def _cor_ativa(self, tipo):
        cores = {
            "number": "#4b5563",
            "operator": "#1d4ed8",
            "equal": "#15803d",
            "danger": "#b91c1c",
            "warning": "#d97706",
        }
        return cores[tipo]

    def _configurar_teclado(self):
        self.janela.bind("<Return>", lambda evento: self._calcular())
        self.janela.bind("<BackSpace>", lambda evento: self._apagar())
        self.janela.bind("<Escape>", lambda evento: self._limpar())
        self.janela.bind("<Key>", self._tecla_digitada)

    def _tecla_digitada(self, evento):
        if evento.char in "0123456789.+-*/%()":
            self._adicionar(evento.char)

    def _acao(self, valor):
        if valor == "=":
            self._calcular()
        elif valor == "C":
            self._limpar()
        elif valor == "DEL":
            self._apagar()
        else:
            self._adicionar(valor)

    def _adicionar(self, valor):
        self.expressao.set(self.expressao.get() + valor)

    def _limpar(self):
        self.expressao.set("")

    def _apagar(self):
        self.expressao.set(self.expressao.get()[:-1])

    def _calcular(self):
        texto = self.expressao.get().strip()
        if not texto:
            return

        try:
            arvore = ast.parse(texto, mode="eval")
            resultado = AvaliadorSeguro().visit(arvore)

            if isinstance(resultado, float) and resultado.is_integer():
                resultado = int(resultado)

            self.expressao.set(str(resultado))
        except ZeroDivisionError:
            messagebox.showerror("Erro", "Nao e possivel dividir por zero.")
        except Exception:
            messagebox.showerror("Erro", "Expressao invalida.")

    def executar(self):
        self.janela.mainloop()


if __name__ == "__main__":
    Calculadora().executar()
