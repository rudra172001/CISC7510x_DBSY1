# CISC 7510X HW# 8 - Daily Encrypted Database Backup

Rudra Patel

This is how I set up my backup and how to run it. I did everything on a Mac using Python, SQLite, GnuPG and cron.

## What's in here

- `backup.py` - the backup script
- `README.md` - this file
- `HW8_Rudra_Patel.docx` - the full write-up with screenshots of every step

## 1. Installing GnuPG

First, I installed GnuPG with Homebrew (Homebrew was already on my Mac):

```
brew install gnupg
```

It asks if you want to continue, so type `y` and press Enter.

## 2. Making the key pair

Next, I made my public/private key pair:

```
gpg --quick-generate-key "Rudra Patel <rudrapatel172001@gmail.com>" default default never
```

A box pops up asking for a passphrase. I typed it, pressed Tab to get to the Repeat field, typed it again and hit Enter. The public key is what encrypts the backups, and only the private key can decrypt them.

My key fingerprint is `10525F684B2EDEBDAEED90C5915691E8B4378438`. My full public key is in the Word doc.

## 3. Making the database

Then I went into my homework folder and made a small SQLite database called `shop.db` with a `customers` table and six rows:

```
cd ~/Desktop/College/Database/CiscHW8
sqlite3 shop.db "CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT);
INSERT INTO customers (name, email, city) VALUES
('Rudra Patel','rudra@gmail.com','Queens'),
('Alex','alex@gmail.com','Brooklyn'),
('Nandani','nandani@gmail.com','Manhattan'),
('Manthan','manthan@gmail.com','Queens'),
('Sarah','sarah@gmail.com','Bronx'),
('Angela','angela@gmail.com','Staten Island');"
```

To check that it worked, I ran:

```
sqlite3 shop.db "SELECT * FROM customers;"
```

## 4. The backup script

After that, I put `backup.py` in the same folder as `shop.db`. It reads the `customers` table, writes it to a comma-delimited CSV that's gzipped as it's written, encrypts it with my public key, and then deletes the unencrypted copy. Each run leaves one file like `backups/customers_2026-11-30.csv.gz.gpg`.

I used full paths in the script because cron doesn't have the normal PATH, so it can't find `gpg` from Homebrew otherwise.

## 5. Running it and checking the backup

Then I ran it once by hand:

```
python3 backup.py
```

To make sure the backup actually works, I decrypted it and unzipped it:

```
gpg -d backups/customers_2026-11-30.csv.gz.gpg | gunzip
```

It asks for the passphrase (mine is `RUDRA1701`) and prints the six rows as CSV.

## 6. Setting it up to run daily with cron

Cron needs the full path to Python, so I found it first:

```
which python3
```

Then I added the cron job:

```
(crontab -l 2>/dev/null; echo "0 21 * * * /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/rudra/Desktop/College/Database/CiscHW8/backup.py") | crontab -
```

**The crontab line:**

```
0 21 * * * /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/rudra/Desktop/College/Database/CiscHW8/backup.py
```

`0 21 * * *` means it runs at 9:00 PM every day. You can check it's saved with `crontab -l`, or add the line by hand with `crontab -e`.

## 7. Letting cron into the Desktop folder

My folder is on the Desktop, and macOS blocks cron from there by default, so the job would just fail quietly. To fix that, I went to:

System Settings > Privacy & Security >F ull Disk Access > click **+** > press Cmd + Shift + G > typed `/usr/sbin/cron` >Open, and made sure cron was switched on.

## 8. Testing cron

I didn't want to wait until 9 PM, so I deleted the backup and added a test job for 5:08 PM:

```
rm backups/customers_2026-11-30.csv.gz.gpg
(crontab -l; echo "8 17 * * * /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/rudra/Desktop/College/Database/CiscHW8/backup.py") | crontab -
```

After 5:08, I ran `ls backups` and the new backup was there, so cron ran it by itself. Then I set the crontab back to just the 9 PM line:

```
echo "0 21 * * * /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/rudra/Desktop/College/Database/CiscHW8/backup.py" | crontab -
```

## Running it on your own Mac

The script has my folder path and my key's email in it, so you'd need to:

1. Install GnuPG and make your own key (steps 1 and 2)
2. In `backup.py`, change `folder` to wherever your `shop.db` is, and change the email after `-r` to your key's email
3. If `gpg` isn't at `/opt/homebrew/bin/gpg` (Intel Macs use `/usr/local/bin/gpg`), run `which gpg` and use that path
4. Run `python3 backup.py` once, then add the crontab line with your own paths
