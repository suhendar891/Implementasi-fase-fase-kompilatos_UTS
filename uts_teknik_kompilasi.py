import re

# Definisi Node AST
class AST:
    pass

class BinOp(AST):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class Num(AST):
    def __init__(self, value):
        self.value = value

class Var(AST):
    def __init__(self, name):
        self.name = name

class ParserError(Exception):
    pass

# MiniCompiler
class MiniCompiler:
    def __init__(self, source, env):
        # Tokenize termasuk operator ^ sekarang
        self._tokens = iter(re.findall(r'[a-zA-Z_]\w*|\d+(?:\.\d+)?|[+*/()\^-]', source) + ['?'])
        self._current = None
        self._env = env
        self._temp_count = 0
        self.advance()

    def advance(self):
        try:
            self._current = next(self._tokens)
        except StopIteration:
            self._current = None

    def expect(self, expected):
        if self._current != expected and not (expected == "ID" and self._current.isalnum()):
            raise ParserError(f"Expected {expected}, found {self._current}")
        token = self._current
        self.advance()
        return token

    # Factor: angka, variabel, atau ekspresi dalam ()
    def factor(self):
        token = self._current
        if token is not None and token.replace('.', '', 1).isdigit():
            self.advance()
            return Num(float(token) if '.' in token else int(token))
        elif token and token.isalpha():
            if token not in self._env:
                raise ParserError(f"Semantic Error: Undefined variable '{token}'")
            self.advance()
            return Var(token)
        elif token == '(':
            self.advance()
            node = self.expr()
            self.expect(')')
            return node
        raise ParserError(f"Unexpected token: {token}")

    # Power: operator ^
    def power(self):
        node = self.factor()
        while self._current == '^':
            op = self._current
            self.advance()
            node = BinOp(left=node, op=op, right=self.factor())
        return node

    # Term: operator * dan /
    def term(self):
        node = self.power()
        while self._current in ('*', '/'):
            op = self._current
            self.advance()
            node = BinOp(left=node, op=op, right=self.power())
        return node

    # Expr: operator + dan -
    def expr(self):
        node = self.term()
        while self._current in ('+', '-'):
            op = self._current
            self.advance()
            node = BinOp(left=node, op=op, right=self.term())
        return node

    # Generate Three Address Code
    def generate_tac(self, node):
        if isinstance(node, Num):
            return str(node.value)
        if isinstance(node, Var):
            return node.name

        left_val = self.generate_tac(node.left)
        right_val = self.generate_tac(node.right)

        self._temp_count += 1
        temp_name = f"t{self._temp_count}"
        print(f"{temp_name} = {left_val} {node.op} {right_val}")
        return temp_name

# ===== Contoh Uji Coba =====
if __name__ == "__main__":
    source_code = "a ^ 2 + b * c"
    symbol_table = {'a': 5, 'b': 10, 'c': 2}

    try:
        print(f"Input: {source_code}")
        compiler = MiniCompiler(source_code, symbol_table)
        ast_root = compiler.expr()

        print("\n--- Output Three Address Code (TAC) ---")
        compiler.generate_tac(ast_root)
    except Exception as e:
        print(f"Error: {e}")


 # INI ADALAH JAWABAN DARI SOAL YANG DIBERIKAN:
        """ 
1. Mengapa power() harus dipanggil di dalam term(), bukan sebaliknya?
power() menangani operator pangkat (^).
term() menangani operator perkalian dan pembagian (* /).
Dalam Operator Precedence (prioritas operator):
^   → paling tinggi
* / → sedang
+ - → paling rendah
Jika kita memanggil term() di dalam power(), maka * / akan dievaluasi lebih dulu daripada ^, yang salah secara matematis.
Dengan memanggil power() di dalam term(), kita memastikan ^ dievaluasi sebelum * /, sehingga hierarki operasi benar:

Contoh: a ^ 2 * b

Yang benar: (a ^ 2) * b → pangkat dulu, baru kali
Kalau dibalik: a ^ (2 * b) → salah interpretasi

Jadi urutan pemanggilan fungsi di parser mencerminkan prioritas operator.

2. Apa yang terjadi pada fase Analisis Semantik jika variabel z digunakan tapi tidak ada di symbol_table?
Di fungsi factor() ada pemeriksaan:
elif token and token.isalpha():
    if token not in self._env:
        raise ParserError(f"Semantic Error: Undefined variable '{token}'")
Jika variabel tidak ada di symbol_table (self._env), MiniCompiler akan menimbulkan error semantik:
Semantic Error: Undefined variable 'z'
Ini mencegah penggunaan variabel yang belum didefinisikan, sesuai aturan analisis semantik: semua variabel harus diketahui sebelum dievaluasi.
3. Mengapa dalam TAC, instruksi untuk a ^ 2 muncul sebelum instruksi untuk +?
TAC (Three Address Code) merepresentasikan urutan evaluasi ekspresi.
Untuk a ^ 2 + b * c:
t1 = a ^ 2
t2 = b * c
t3 = t1 + t2
Alasan:
Operator ^ memiliki prioritas lebih tinggi daripada +.
Sebelum melakukan penjumlahan (+), compiler harus mengetahui nilai hasil pangkat (a ^ 2).
Dengan begitu, TAC memastikan evaluasi dari yang paling dalam/tinggi prioritas ke yang lebih rendah, sehingga hasil akhir tetap benar."""