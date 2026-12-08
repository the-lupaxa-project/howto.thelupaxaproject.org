---
title: Add SSH TOTP
card_title: Add SSH TOTP
summary: Require an SSH key, then a Google Authenticator code, on Ubuntu and Debian.
tags:
  - ssh
  - totp
  - pam
added: "2026-12-08T13:35:00+00:00"
---

This guide targets Ubuntu and Debian with OpenSSH and PAM. It configures two-factor authentication using an SSH public key followed by a time-based one-time password (TOTP).
Google Authenticator runs on your phone; the server uses the open-source Google Authenticator PAM module. No Google account or internet connection is required for code verification.

## 1. Prepare the Server

Keep your existing SSH session open throughout the procedure. Ensure you have sudo access, a working SSH key login and preferably an independent console or recovery mechanism. Do not close your original session until a new login succeeds.

Install the PAM module:

```bash
sudo apt update
sudo apt install libpam-google-authenticator
```

On Fedora/RHEL-family systems the package is commonly named `google-authenticator` (repository availability varies), the SSH service is usually `sshd`, and PAM configuration differs. The remaining PAM instructions are specifically for Debian/Ubuntu.

Check the server clock:

```bash
timedatectl status
```

Ensure time synchronisation is active. TOTP depends on accurate clocks on both the server and phone.

Back up your configuration:

```bash
sudo cp -a /etc/pam.d/sshd /etc/pam.d/sshd.pre-totp
sudo cp -a /etc/ssh/sshd_config /etc/ssh/sshd_config.pre-totp
```

Also back up any SSH configuration drop-ins you intend to change.

## 2. Enrol Each SSH User

Install Google Authenticator on your phone. Log in as the actual user who will connect over SSH and run (without sudo):

```bash
google-authenticator
```

Answer yes to time-based tokens. Scan the displayed QR code using the app, or enter the setup key manually. Save the emergency scratch codes securely offline. Each scratch code can be used once instead of a TOTP code.

Recommended answers to the remaining prompts:

| Prompt                                    | Answer               |
| ----------------------------------------- | -------------------- |
| Update the `.google_authenticator` file?  | Yes                  |
| Disallow multiple uses of the same token? | Yes                  |
| Increase the time-skew window?            | No, unless necessary |
| Enable rate limiting?                     | Yes                  |

The secret is stored in `~/.google_authenticator`. Keep it private and owned by the user, with mode 600. Never commit it to Git or share the QR code.

Repeat enrolment for every user who must log in over SSH before enforcing TOTP globally. Users without an enrolled secret will otherwise be denied access.

## 3. Configure PAM

Edit the SSH-specific PAM configuration:

```bash
sudoedit /etc/pam.d/sshd
```

On a standard Debian/Ubuntu installation, locate:

```text
@include common-auth
```

Replace that line with:

```text
auth required pam_google_authenticator.so
```

This makes the keyboard-interactive authentication stage request a TOTP code rather than the Unix account password.
Preserve the existing account and session directives, including `common-account` and `common-session`. Do not change `/etc/pam.d/common-auth` globally.

Do not add `nullok` if TOTP must be mandatory: it permits the module to skip users without a configured secret. If your server has a customised PAM authentication stack, review it before making this change.

## 4. Configure OpenSSH

Edit:

```bash
sudoedit /etc/ssh/sshd_config
```

Set the following global directives, before any `Match` blocks:

```text
UsePAM yes
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication yes
AuthenticationMethods publickey,keyboard-interactive:pam
```

The comma means both methods must succeed, in order. `PasswordAuthentication no` disables the standalone SSH password method; the PAM change above is what removes the Unix password prompt from the keyboard-interactive stage.

Older OpenSSH releases may use `ChallengeResponseAuthentication` as an alias for `KbdInteractiveAuthentication`. Avoid conflicting values.

Check `/etc/ssh/sshd_config.d/*.conf` and any `Match` blocks for conflicting settings. OpenSSH generally uses the first obtained value for a directive, so appending settings at the bottom may not override existing settings.

## 5. Validate and Reload

Check syntax and effective configuration:

```bash
sudo sshd -t
sudo sshd -T | grep -E '^(usepam|pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|authenticationmethods) '
```

If using `Match` rules, inspect effective settings for the relevant user and client using `sshd -T -C user=alice,host=client.example,addr=192.0.2.10` (replace the example values).

Expected global settings:

```text
usepam yes
pubkeyauthentication yes
passwordauthentication no
kbdinteractiveauthentication yes
authenticationmethods publickey,keyboard-interactive:pam
```

Only if validation succeeds, reload SSH:

```bash
sudo systemctl reload ssh
```

On distributions using the `sshd` service name, use `sudo systemctl reload sshd` instead.

## 6. Test Authentication

Keep your original session open. From a second terminal, establish a fresh connection (without reusing an existing multiplexed connection):

```bash
ssh -o ControlPath=none -o IdentitiesOnly=yes -i ~/.ssh/id_ed25519 alice@server.example.com
```

Replace the username, hostname and key path with your own values. After the SSH key is accepted, you should see a prompt similar to:

```text
Verification code:
```

Enter the current six-digit code from Google Authenticator. If your private key is encrypted, your client may also ask for its local passphrase.

Verify that a fresh connection with a valid key and correct code succeeds, an incorrect code fails, and a connection without a valid key fails. To test without a key:

```bash
ssh -o ControlPath=none -o PubkeyAuthentication=no alice@server.example.com
```

Avoid repeated failed attempts because rate limits or intrusion-prevention tools may temporarily block you.

## 7. Troubleshooting

| Problem                       | Check                                                                                         |
| ----------------------------- | --------------------------------------------------------------------------------------------- |
| No verification prompt        | Effective `AuthenticationMethods`, keyboard-interactive settings, and connection multiplexing |
| Code always rejected          | Clock synchronisation, correct account in the app, secret ownership and permissions           |
| Unix password requested       | SSH PAM authentication stack still includes password authentication                           |
| Permission denied before TOTP | SSH key, authorised keys, account restrictions                                                |
| Automated jobs stop working   | Mandatory interactive TOTP affects Git, SCP, SFTP, rsync and unattended SSH jobs              |

View server logs:

```bash
sudo journalctl -u ssh -n 100 --no-pager
```

Depending on the distribution, use `-u sshd` or inspect `/var/log/auth.log` if present. For client-side debugging, use `ssh -vvv`.

## 8. Roll Back if Necessary

From the original session or recovery console:

```bash
sudo cp -a /etc/pam.d/sshd.pre-totp /etc/pam.d/sshd
sudo cp -a /etc/ssh/sshd_config.pre-totp /etc/ssh/sshd_config
```

Restore any modified drop-ins from their backups as well. Then validate and reload:

```bash
sudo sshd -t && sudo systemctl reload ssh
```

Test a fresh login before closing your recovery session.

## 9. Ongoing Security

- Keep emergency codes in a secure location separate from the phone.
- If a phone or TOTP secret is compromised, re-enrol the affected account through a trusted session or console and invalidate the old secret and recovery codes.
- Keep SSH and the PAM module patched.
- TOTP is not phishing-resistant. Consider hardware-backed FIDO2 SSH keys where appropriate.
- Plan separately for unattended service accounts; do not weaken interactive users' authentication simply to accommodate automation.

## References

- [Google Authenticator PAM module](https://github.com/google/google-authenticator-libpam)
- [OpenSSH sshd_config manual](https://man.openbsd.org/sshd_config)
- [OpenSSH sshd manual](https://man.openbsd.org/sshd)

These instructions assume a standard Debian/Ubuntu PAM configuration and have not been tested against your particular server. Review local configuration and verify access before deployment.
