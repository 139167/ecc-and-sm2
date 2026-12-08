# ECC & SM2 · 椭圆曲线密码学实验

同一个密码学问题的两条实现路径：**调用成熟库**，和**从有限域运算开始自己造**。

```
java/    用 BouncyCastle 实现国密 SM2 的加解密（生产级做法）
python/  从逆元/点加/倍点写起的椭圆曲线 + tkinter 图形界面（教学级做法）
```

---

## java/ · SM2 加解密

用 BouncyCastle 的 `GMNamedCurves.getByName("sm2p256v1")` 取标准参数，实现：

- 生成 SM2 密钥对（65 字节非压缩公钥 `04||X||Y`、32 字节私钥）
- `SM2Engine` 两种密文排列：`C1C3C2` / `C1C2C3`（国密规范新旧两种顺序）
- 从十六进制公钥/私钥字符串还原 `BCECPublicKey` / `BCECPrivateKey`

### 运行

```bash
cd java
mvn compile exec:java
```

会打印一对随机密钥，然后等你输入明文，输出密文，再解回明文验证。只需要 JDK 11+ 和 Maven，BouncyCastle 由 Maven 自动下载。

> 早期版本是把 `bcprov-jdk18on-177.jar` 放进 `lib/` 手动加 Referenced Libraries，现在改成 Maven 管理依赖。

---

## python/ · 手写椭圆曲线

| 文件 | 内容 |
|---|---|
| `cipolla_basic.py` | Cipolla 算法求模平方根的第一版 |
| `cipolla.py` | Cipolla 算法（Legendre 符号 + 二次扩域），ECC 求点坐标要从 x 反解 y，这步绕不开 |
| `ecc_core.py` | 完整 ECC：求逆元、辗转相除、点加/倍点、求点阶、由 x 找 y |
| `ecc_gui.py` | 上面这套运算的 tkinter 界面 |

核心公式，都是教科书上那套：

```
P + Q (P≠Q):  k = (y2 - y1) / (x2 - x1) mod p
P + P       :  k = (3x1² + a) / (2y1)   mod p
x3 = k² - x1 - x2 mod p
y3 = k(x1 - x3) - y1  mod p
```

因为有限域里没有除法，"除以分母"实际是**乘分母的模逆元**——所以 `get_inverse()` 用的是暴力枚举，`get_gcd()` 用辗转相除先约分把数字压小。这也是为什么在 256 位曲线上这套纯 Python 实现会慢到不可用：暴力求逆元是 O(p)。真要用得换扩展欧几里得算法。

### 运行

```bash
python python/ecc_gui.py        # 图形界面
python python/ecc_core.py       # 命令行
```

纯标准库，不需要装任何依赖。

---

## 说明

- 这是一次学习性实现，**没有做侧信道防护**（求逆元的暴力枚举本身就是时间侧信道），不要用在任何真实场景。
- 当初还想用 GMSSL 的 C 库做一版 C++ 实现，最后没走通，那个工程已经删掉了。真正的生产做法还是上面 `java/` 那种——用经过审计的库。

## 许可证

MIT
