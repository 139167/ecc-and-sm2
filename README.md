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
| `cipolla.py` | Cipolla 算法求模平方根（扩域快速幂实现，带自检） |
| `ecc_core.py` | 完整 ECC：求逆元、辗转相除、点加/倍点、求点阶、由 x 找 y、加解密 |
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
python python/cipolla.py     # 自检：6 组 (n, p) 验证根是否正确
python python/ecc_core.py    # 命令行加/解密，会依次询问曲线参数 a、b、p 和明文
python python/ecc_gui.py     # 图形界面
```

**纯标准库，不需要装任何依赖。**

`ecc_core.py` 是交互式的：会要你输入 `a`、`b`、`p`（素数）和待加密的字符，然后打印密文点对再解回明文。想快速验证算法，直接跑 `cipolla.py` 的自检就行。

---

## 说明

- 这是一次学习性实现，**没有做侧信道防护**（求逆元的暴力枚举本身就是时间侧信道），不要用在任何真实场景。
- 当初还想用 GMSSL 的 C 库做一版 C++ 实现，最后没走通，那个工程已经删掉了。真正的生产做法还是上面 `java/` 那种——用经过审计的库。
- `cipolla.py` 重写过一次：原版用"逐次平方找根"的写法，`r = i` 直接取了内层 for 的循环变量，在某些 `a` 上会死循环不返回。现在改成扩域快速幂 $(a+\sqrt{t})^{(p+1)/2}$，并加了自检。
- 原来还有一个 `cipolla_basic.py`，用 `isinstance(np.sqrt(...), int)` 判断完全平方——`np.sqrt` 返回的是 `float`，这个判断恒为 `False`，所以它永远输出 `None`，已删除。

## 许可证

MIT
