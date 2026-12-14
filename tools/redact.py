#!/usr/bin/env python3
"""redact — personal data out of a saved web page before it goes into a (public) repo.

Keeps the page's STRUCTURE (tags, classes, roles, column headers) — what a tool needs to learn to read it — and replaces:
  · order numbers (123-1234567-1234567, 12-34567-89012, long AliExpress / Shopify numbers) → same shape, fake digits
  · e-mails, phone numbers, UK / US postcodes → placeholders
  · names / streets you list with --also "Jane Smith" --also "12 High Street" (and the store / seller name)
  · <script> bodies, inline images (data:), tokens in URLs (?token=, csrf, session…)
Money amounts are kept (they are what a test checks) unless --money.

Usage: python3 tools/redact.py page.html [--also TEXT …] [--money] > page-structures/name.html
"""
import argparse, random, re, sys

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('file'); ap.add_argument('--also', action='append', default=[]); ap.add_argument('--money', action='store_true')
    a = ap.parse_args()
    s = open(a.file, encoding='utf-8', errors='ignore').read()
    rnd = random.Random(7)
    keep = {}
    def fake(m):
        t = m.group(0)
        if t not in keep: keep[t] = re.sub(r'\d', lambda _: str(rnd.randint(0, 9)), t)
        return keep[t]
    s = re.sub(r'<script\b[^>]*>.*?</script>', '<script></script>', s, flags=re.S | re.I)
    s = re.sub(r'data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]{40,}', 'data:,', s)
    s = re.sub(r'(?i)([?&](?:token|csrf|session|sid|auth|key|signature|sig)[^=&"\']*=)[^&"\'\s]+', r'\1REDACTED', s)
    # Amazon seller / merchant ids (not the public marketplace ids) and payment event ids
    MKT = {'A1F83G8C2ARO7P', 'ATVPDKIKX0DER', 'A1PA6795UKMFR9', 'A13V1IB3VIYZZH', 'APJ6JRA9NG5V4', 'A1RKKUPIHCS9HS', 'A1805IZSGTT6HS', 'A2NODRKZP88ZB9', 'A1C3SOZRARQ6R3', 'AMEN7PMS3EDWL', 'A2EUQ1WTGCTBG2', 'A1AM78C64UM0Y8', 'A39IBJ37TRP1C6', 'A1VC38T7YXB528', 'A21TJRUUN4KGV'}
    s = re.sub(r'\bA[0-9A-Z]{11,15}\b', lambda m: m.group(0) if m.group(0) in MKT or not re.search(r'\d', m.group(0)) else 'AREDACTEDSELLER', s)
    s = re.sub(r'((?:financialEventId|eventId|sellerId|merchantId|customerId)=)[^&"\'\s<]+', r'\1REDACTED', s, flags=re.I)
    s = re.sub(r'\b\d{3}-\d{7}-\d{7}\b', fake, s)              # Amazon order
    s = re.sub(r'\b\d{2}-\d{5}-\d{5}\b', fake, s)              # eBay order
    s = re.sub(r'\b\d{13,20}\b', fake, s)                       # AliExpress / Shopify / tracking numbers
    s = re.sub(r'[\w.+-]+@[\w-]+\.[\w.-]+', 'buyer@example.com', s)
    s = re.sub(r'(?<![\w£$€.])\+\d{1,3}[\s-]?\d[\d\s().-]{6,}\d(?![\d.,])', '+44 7700 900000', s)   # +44 7… / +1 585-434-…
    s = re.sub(r'(?<![\w£$€.-])(?:\+\d{1,3}[\s-]?|0)\d[\d ()]{7,}\d(?![\d.,-])', '+44 7700 900000', s)   # (+44… / 07…; not order numbers)
    s = re.sub(r'\b[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}\b', 'AB1 2CD', s)
    for t in a.also:
        if t.strip(): s = re.sub(re.escape(t.strip()), 'REDACTED', s, flags=re.I)
    if a.money: s = re.sub(r'([£$€])\s?\d[\d,]*\.\d{2}', r'\g<1>9.99', s)
    sys.stdout.write(s)
    print(f'✔ redacted: {len(keep)} numbers changed; check the file before you publish it', file=sys.stderr)

if __name__ == '__main__':
    main()
