"""
大数运算库 —— 基于字符串表示的任意精度整数运算
支持：加法、减法、乘法、除法、取模、幂运算、比较运算
"""


class BigInt:
    """任意精度整数类，内部用字符串存储每一位数字"""

    __slots__ = ("_digits", "_sign")

    def __init__(self, value="0"):
        if isinstance(value, BigInt):
            self._digits = value._digits
            self._sign = value._sign
            return

        s = str(value).strip()
        if not s:
            s = "0"

        if s[0] == "-":
            self._sign = -1
            s = s[1:]
        elif s[0] == "+":
            self._sign = 1
            s = s[1:]
        else:
            self._sign = 1

        s = s.lstrip("0") or "0"
        if s == "0":
            self._sign = 1

        if not s.isdigit():
            raise ValueError(f"无效的整数表示: {value}")

        self._digits = s

    # ── 工具方法 ──────────────────────────────────────────────

    def is_zero(self):
        return self._digits == "0"

    def abs_gt(self, other):
        """绝对值是否大于 other"""
        if len(self._digits) != len(other._digits):
            return len(self._digits) > len(other._digits)
        return self._digits > other._digits

    def abs_eq(self, other):
        return self._digits == other._digits

    def abs_ge(self, other):
        return not self._abs_lt(other)

    def _abs_lt(self, other):
        if len(self._digits) != len(other._digits):
            return len(self._digits) < len(other._digits)
        return self._digits < other._digits

    def _clone(self):
        r = BigInt.__new__(BigInt)
        r._digits = self._digits
        r._sign = self._sign
        return r

    def _set_abs(self, digits):
        d = digits.lstrip("0") or "0"
        self._digits = d
        if d == "0":
            self._sign = 1

    # ── 核心算术 ──────────────────────────────────────────────

    @staticmethod
    def _add_abs(a, b):
        """无符号加法：返回 |a| + |b| 的字符串"""
        i, j = len(a) - 1, len(b) - 1
        carry = 0
        result = []
        while i >= 0 or j >= 0 or carry:
            da = int(a[i]) if i >= 0 else 0
            db = int(b[j]) if j >= 0 else 0
            s = da + db + carry
            result.append(str(s % 10))
            carry = s // 10
            i -= 1
            j -= 1
        return "".join(reversed(result))

    @staticmethod
    def _sub_abs(a, b):
        """无符号减法：a >= b，返回 a - b 的字符串"""
        i, j = len(a) - 1, len(b) - 1
        borrow = 0
        result = []
        while i >= 0:
            da = int(a[i]) - borrow
            db = int(b[j]) if j >= 0 else 0
            if da < db:
                da += 10
                borrow = 1
            else:
                borrow = 0
            result.append(str(da - db))
            i -= 1
            j -= 1
        return "".join(reversed(result)).lstrip("0") or "0"

    @staticmethod
    def _mul_abs(a, b):
        """无符号乘法（竖式法）"""
        if a == "0" or b == "0":
            return "0"
        la, lb = len(a), len(b)
        result = [0] * (la + lb)
        for i in range(la - 1, -1, -1):
            for j in range(lb - 1, -1, -1):
                mul = int(a[i]) * int(b[j])
                pos_lo = i + j + 1
                pos_hi = i + j
                s = mul + result[pos_lo]
                result[pos_lo] = s % 10
                result[pos_hi] += s // 10
        # 处理进位
        for k in range(len(result) - 1, 0, -1):
            if result[k] >= 10:
                result[k - 1] += result[k] // 10
                result[k] %= 10
        s = "".join(str(d) for d in result).lstrip("0")
        return s or "0"

    @staticmethod
    def _divmod_abs(a, b):
        """无符号除法：返回 (商, 余数) 的字符串元组"""
        if b == "0":
            raise ZeroDivisionError("除数不能为零")
        if len(a) < len(b) or (len(a) == len(b) and a < b):
            return ("0", a)

        result = []
        remainder = ""
        for ch in a:
            remainder = (remainder + ch).lstrip("0") or "0"
            # 试商：找到最大的 q 使得 q * b <= remainder
            q = 0
            low, high = 0, 9
            while low <= high:
                mid = (low + high) // 2
                product = BigInt._mul_abs(b, str(mid))
                if BigInt._le_abs(product, remainder):
                    q = mid
                    low = mid + 1
                else:
                    high = mid - 1
            result.append(str(q))
            product = BigInt._mul_abs(b, str(q))
            remainder = BigInt._sub_abs(remainder, product)

        quotient = "".join(result).lstrip("0") or "0"
        return (quotient, remainder)

    @staticmethod
    def _le_abs(a, b):
        """a <= b （无符号比较）"""
        if len(a) != len(b):
            return len(a) < len(b)
        return a <= b

    @staticmethod
    def _pow_mod(base, exp, mod):
        """快速幂取模：base^exp % mod"""
        if mod == "1":
            return "0"
        result = "1"
        base = BigInt._divmod_abs(base, mod)[1]
        while exp != "0":
            if exp[-1] in "13579":
                result = BigInt._divmod_abs(BigInt._mul_abs(result, base), mod)[1]
            base = BigInt._divmod_abs(BigInt._mul_abs(base, base), mod)[1]
            exp = BigInt._half_str(exp)
        return result

    @staticmethod
    def _half_str(s):
        """将十进制字符串除以 2（整除）"""
        result = []
        carry = 0
        for ch in s:
            num = carry * 10 + int(ch)
            result.append(str(num // 2))
            carry = num % 2
        return "".join(result).lstrip("0") or "0"

    @staticmethod
    def _gcd_abs(a, b):
        """辗转相除法求最大公约数"""
        while b != "0":
            a, b = b, BigInt._divmod_abs(a, b)[1]
        return a

    # ── 运算符重载 ────────────────────────────────────────────

    def __add__(self, other):
        if not isinstance(other, BigInt):
            other = BigInt(other)
        r = BigInt.__new__(BigInt)
        if self._sign == other._sign:
            r._digits = self._add_abs(self._digits, other._digits)
            r._sign = self._sign
        else:
            if self.abs_gt(other):
                r._digits = self._sub_abs(self._digits, other._digits)
                r._sign = self._sign
            else:
                r._digits = self._sub_abs(other._digits, self._digits)
                r._sign = other._sign
        if r._digits == "0":
            r._sign = 1
        return r

    def __sub__(self, other):
        if not isinstance(other, BigInt):
            other = BigInt(other)
        neg_other = other._clone()
        neg_other._sign = -neg_other._sign
        return self + neg_other

    def __mul__(self, other):
        if not isinstance(other, BigInt):
            other = BigInt(other)
        r = BigInt.__new__(BigInt)
        r._digits = self._mul_abs(self._digits, other._digits)
        r._sign = 1 if self._sign == other._sign else -1
        if r._digits == "0":
            r._sign = 1
        return r

    def __floordiv__(self, other):
        if not isinstance(other, BigInt):
            other = BigInt(other)
        q, _ = self._divmod_abs(self._digits, other._digits)
        r = BigInt.__new__(BigInt)
        r._digits = q
        r._sign = 1 if self._sign == other._sign else -1
        if r._digits == "0":
            r._sign = 1
        # Python 语义：向负无穷取整
        if r._sign == -1 and _ != "0":
            r._digits = self._add_abs(r._digits, "1")
            r._sign = -1
        return r

    def __mod__(self, other):
        if not isinstance(other, BigInt):
            other = BigInt(other)
        _, rem = self._divmod_abs(self._digits, other._digits)
        r = BigInt.__new__(BigInt)
        r._digits = rem
        r._sign = 1
        # Python 语义：余数与除数同号
        if self._sign == -1 and rem != "0":
            r = other._clone() if other._sign == 1 else BigInt(-other)
            r._digits = self._sub_abs(other._digits if other._sign == 1 else other._digits, rem)
            if other._sign == -1:
                r._sign = -1
        return r

    def __pow__(self, exp, mod=None):
        if not isinstance(exp, BigInt):
            exp = BigInt(exp)
        if exp._sign == -1:
            raise ValueError("不支持负指数")
        if mod is not None:
            if not isinstance(mod, BigInt):
                mod = BigInt(mod)
            r = self._pow_mod(self._digits, exp._digits, mod._digits)
            result = BigInt(r)
            if self._sign == -1 and exp._digits[-1] in "13579":
                result._sign = -1 if mod._sign == 1 else 1
            return result
        # 快速幂
        base = self._clone()
        result = BigInt(1)
        e = exp._digits
        while e != "0":
            if e[-1] in "13579":
                result = result * base
            base = base * base
            e = self._half_str(e)
        if self._sign == -1 and exp._digits[-1] in "13579":
            result._sign = -1
        return result

    def __neg__(self):
        r = self._clone()
        if not r.is_zero():
            r._sign = -r._sign
        return r

    def __abs__(self):
        r = self._clone()
        r._sign = 1
        return r

    # ── 比较运算 ──────────────────────────────────────────────

    def __eq__(self, other):
        if not isinstance(other, BigInt):
            other = BigInt(other)
        return self._sign == other._sign and self._digits == other._digits

    def __lt__(self, other):
        if not isinstance(other, BigInt):
            other = BigInt(other)
        if self._sign != other._sign:
            return self._sign < other._sign
        if self._sign == 1:
            return self._abs_lt(other)
        return other._abs_lt(self)

    def __le__(self, other):
        return self == other or self < other

    def __gt__(self, other):
        return not self <= other

    def __ge__(self, other):
        return not self < other

    def __ne__(self, other):
        return not self == other

    # ── 其他运算 ──────────────────────────────────────────────

    def gcd(self, other):
        """求最大公约数"""
        if not isinstance(other, BigInt):
            other = BigInt(other)
        return BigInt(self._gcd_abs(self._digits, other._digits))

    def lcm(self, other):
        """求最小公倍数"""
        g = self.gcd(other)
        return abs(self * other) // g

    # ── 类型转换 ──────────────────────────────────────────────

    def __int__(self):
        return int(("-" if self._sign == -1 else "") + self._digits)

    def __str__(self):
        return ("-" if self._sign == -1 else "") + self._digits

    def __repr__(self):
        return f"BigInt('{self}')"

    def __bool__(self):
        return not self.is_zero()

    def __hash__(self):
        return hash(str(self))


# ── 便捷函数 ──────────────────────────────────────────────────

def add(a, b):
    return BigInt(a) + BigInt(b)

def sub(a, b):
    return BigInt(a) - BigInt(b)

def mul(a, b):
    return BigInt(a) * BigInt(b)

def div(a, b):
    return BigInt(a) // BigInt(b)

def mod(a, b):
    return BigInt(a) % BigInt(b)

def pow_mod(base, exp, m):
    return BigInt(base) ** BigInt(exp) % BigInt(m)

def gcd(a, b):
    return BigInt(a).gcd(BigInt(b))

def lcm(a, b):
    return BigInt(a).lcm(BigInt(b))


# ── 演示 ──────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  大数运算演示")
    print("=" * 60)

    a = BigInt("123456789012345678901234567890")
    b = BigInt("987654321098765432109876543210")

    print(f"\na = {a}")
    print(f"b = {b}")
    print(f"\na + b = {a + b}")
    print(f"a - b = {a - b}")
    print(f"a * b = {a * b}")
    print(f"b // a = {b // a}")
    print(f"b % a = {b % a}")
    print(f"a > b  = {a > b}")
    print(f"a == b = {a == b}")

    print(f"\nGCD(a, b) = {a.gcd(b)}")
    print(f"LCM(a, b) = {a.lcm(b)}")

    # 阶乘
    n = BigInt(30)
    fact = BigInt(1)
    i = BigInt(2)
    while i <= n:
        fact = fact * i
        i = i + BigInt(1)
    print(f"\n30! = {fact}")

    # 快速幂取模（使用三参数 pow 走快速幂取模路径）
    base = BigInt("123456789")
    exp = BigInt("1000")
    m = BigInt("1000000007")
    print(f"\n{base}^{exp} mod {m} = {pow(base, exp, m)}")

    # 斐波那契
    print("\n斐波那契数列前 30 项：")
    fib_prev, fib_curr = BigInt(0), BigInt(1)
    for _ in range(30):
        print(fib_prev, end=" ")
        fib_prev, fib_curr = fib_curr, fib_prev + fib_curr
    print()
