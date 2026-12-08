from tkinter import messagebox, simpledialog
import tkinter as tk


def get_inverse(value, p):
    for i in range(1, p):
        if (i * value) % p == 1:
            return i
    return -1


def get_gcd(value1, value2):
    if value2 == 0:
        return value1
    else:
        return get_gcd(value2, value1 % value2)


def get_PaddQ(x1, y1, x2, y2, a, p):
    flag = 1

    if x1 == x2 and y1 == y2:
        member = 3 * (x1**2) + a
        denominator = 2 * y1
    else:
        member = y2 - y1
        denominator = x2 - x1

        if member * denominator < 0:
            flag = 0
            member = abs(member)
            denominator = abs(denominator)

    gcd = get_gcd(member, denominator)
    member = member // gcd
    denominator = denominator // gcd
    inverse_deno = get_inverse(denominator, p)
    k = member * inverse_deno
    if flag == 0:
        k = -k
    k = k % p

    x3 = (k**2 - x1 - x2) % p
    y3 = (k * (x1 - x3) - y1) % p

    return x3, y3


def get_order(x0, y0, a, b, p):
    x1 = x0
    y1 = (-1 * y0) % p
    temp_x = x0
    temp_y = y0
    n = 1
    while True:
        n += 1
        xp, yp = get_PaddQ(temp_x, temp_y, x0, y0, a, p)
        if xp == x1 and yp == y1:
            return n + 1
        temp_x = xp
        temp_y = yp


def get_dot(x0, a, b, p):
    y0 = -1
    for i in range(p):
        if i**2 % p == (x0**3 + a * x0 + b) % p:
            y0 = i
            break
    if y0 == -1:
        return False
    x1 = x0
    y1 = (-1 * y0) % p
    return x0, y0, x1, y1


class ECCApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Elliptic Curve Cryptography")

        (
            self.Qx,
            self.Qy,
            self.priv_key,
            self.a,
            self.b,
            self.p,
            self.n,
            self.Px,
            self.Py,
        ) = self.get_key()
        self.c = []

        self.encrypt_button = tk.Button(self.root, text="Encrypt", command=self.encrypt)
        self.encrypt_button.pack()

        self.decrypt_button = tk.Button(self.root, text="Decrypt", command=self.decrypt)
        self.decrypt_button.pack()

    def get_key(self):
        messagebox.showinfo(
            "Elliptic Curve Cryptography", "Please enter the elliptic curve parameters:"
        )
        a = simpledialog.askinteger("Enter Parameter", "Enter a (a > 0):")
        b = simpledialog.askinteger("Enter Parameter", "Enter b (b > 0):")
        p = simpledialog.askinteger("Enter Parameter", "Enter p (prime number):")

        while (4 * (a**3) + 27 * (b**2)) % p == 0:
            messagebox.showerror("Error", "Invalid parameters! Please try again.")
            a = simpledialog.askinteger("Enter Parameter", "Enter a (a > 0):")
            b = simpledialog.askinteger("Enter Parameter", "Enter b (b > 0):")
            p = simpledialog.askinteger("Enter Parameter", "Enter p (prime number):")

        self.get_graph(a, b, p)

        messagebox.showinfo(
            "Elliptic Curve Cryptography", "Please select the base point P:"
        )
        Px = simpledialog.askinteger("Enter Coordinates", "Enter x-coordinate Px:")
        Py = simpledialog.askinteger("Enter Coordinates", "Enter y-coordinate Py:")

        n = get_order(Px, Py, a, b, p)

        priv_key = simpledialog.askinteger(
            "Enter Private Key", "Enter private key k (< {}):".format(n)
        )

        Qx, Qy = get_PaddQ(Px, Py, Px, Py, a, p)
        for i in range(priv_key - 1):
            Qx, Qy = get_PaddQ(Qx, Qy, Px, Py, a, p)

        messagebox.showinfo("Public Key", "Public Key Q: ({}, {})".format(Qx, Qy))

        return Qx, Qy, priv_key, a, b, p, n, Px, Py

    def get_graph(self, a, b, p):
        xy = []
        for i in range(p):
            xy.append(["-" for i in range(p)])

        for i in range(p):
            value = get_dot(i, a, b, p)
            if value != False:
                x0, y0, x1, y1 = value
                xy[x0][y0] = 1
                xy[x1][y1] = 1

        print("Elliptic Curve Graph:")
        for i in range(p):
            temp = p - 1 - i
            if temp >= 10:
                print(temp, end="")
            else:
                print(temp, end="")

            for j in range(p):
                print(xy[j][temp], end="")
            print()

        print(" ", end="")
        for i in range(p):
            if i >= 10:
                print(i, end="")
            else:
                print(i, end="")

        print()

    def encrypt(self):
        r = simpledialog.askinteger(
            "Encrypt", "Enter private key r (< {}):".format(self.n)
        )
        rPx, rPy = get_PaddQ(self.Px, self.Py, self.Px, self.Py, self.a, self.p)
        for i in range(r - 1):
            rPx, rPy = get_PaddQ(rPx, rPy, self.Px, self.Py, self.a, self.p)

        rQx, rQy = get_PaddQ(self.Qx, self.Qy, self.Qx, self.Qy, self.a, self.p)
        for i in range(r - 1):
            rQx, rQy = get_PaddQ(rQx, rQy, self.Qx, self.Qy, self.a, self.p)

        self.c = []

        plain = simpledialog.askstring("Encrypt", "Enter the plaintext:")
        plain = plain.strip()

        messagebox.showinfo("Ciphertext", "Ciphertext: ")

        for char in plain:
            intchar = ord(char)
            cipher = intchar * rQx
            self.c.append([rPx, rPy, cipher])
            messagebox.showinfo("Ciphertext", "({}, {}, {})".format(rPx, rPy, cipher))

    def decrypt(self):
        ciphertext = []  # List to store the ciphertext information

        while True:
            x0 = simpledialog.askinteger(
                "Decrypt",
                "Enter x-coordinate of the ciphertext point (or enter -1 to finish):",
            )
            if x0 == -1:
                break  # Stop the loop if -1 is entered

            y0 = simpledialog.askinteger(
                "Decrypt", "Enter y-coordinate of the ciphertext point:"
            )
            cipher = simpledialog.askinteger("Decrypt", "Enter the ciphertext value:")

            ciphertext.append((x0, y0, cipher))

        # Perform decryption for each set of coordinates
        decrypted_text = ""
        for x0, y0, cipher in ciphertext:
            decrypto_text_x, decrypto_text_y = get_PaddQ(x0, y0, x0, y0, self.a, self.p)
            for i in range(self.priv_key - 1):
                decrypto_text_x, decrypto_text_y = get_PaddQ(
                    decrypto_text_x, decrypto_text_y, x0, y0, self.a, self.p
                )

            decrypted_char = chr(cipher // decrypto_text_x)
            decrypted_text += decrypted_char

        messagebox.showinfo("Manual Decryption", f"Decrypted Text: {decrypted_text}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ECCApp(root)
    root.mainloop()
