# SSH Hardening — Key Enrollment

Keep the existing SSH session and local console available. Do not disable password authentication before a separate key-only login succeeds.

## Audit

```bash
sudo sshd -t
sudo /usr/bin/sshd -T | grep -Ei 'pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|permitrootlogin|authorizedkeysfile'
```

If the filtered output is empty, inspect sudo /usr/bin/sshd -T directly and check its exit status. Do not infer authentication policy from empty output.

```bash
if [ -s ~/.ssh/authorized_keys ]; then
    echo AUTHORIZED_KEYS=PRESENT
else
    echo AUTHORIZED_KEYS=ABSENT
fi
```

## Windows client enrollment

Run in local PowerShell, not the remote shell. Ensure the destination key does not already exist; never overwrite existing keys. Use a passphrase.

```powershell
ssh-keygen -t ed25519 -a 100 -C "oxy7-workstation" -f "$env:USERPROFILE\.ssh\id_ed25519_oxy7"
```

Verify the server host fingerprint before connecting. Replace the documentation-only address and example account privately.

```powershell
Get-Content "$env:USERPROFILE\.ssh\id_ed25519_oxy7.pub" |
    ssh operator@192.0.2.10 "umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys; chmod 700 ~/.ssh; chmod 600 ~/.ssh/authorized_keys"
```

Run enrollment once per key. Never transfer the private key.

## Independent key-only login

```powershell
ssh -i "$env:USERPROFILE\.ssh\id_ed25519_oxy7" -o IdentitiesOnly=yes -o PreferredAuthentications=publickey -o PasswordAuthentication=no operator@192.0.2.10
```

A private-key passphrase prompt is normal. Confirm login succeeds before changing server authentication policy.

## Checkpoint

- Configuration syntax: PASS (operator console).
- Existing remote access: PASS.
- Effective authentication policy: PASS (case-insensitive audit); public-key and password authentication enabled, keyboard-interactive disabled, root login prohibit-password.
- Authorized keys: ABSENT at initial audit.
- Client Ed25519 key generation: PASS.
- Independent login: FAIL on initial attempt; public-key enrollment was not shown before the attempt. Enrollment and retest remain pending.
- Password and root login restrictions: NOT APPLIED.

Keep key material and actual network identifiers outside the public repository.

## Troubleshooting initial public-key rejection

If key generation succeeds but login returns Permission denied (publickey,password), confirm enrollment was completed before generating another key. Verify the server host fingerprint locally with sudo ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub before transferring the public key. After enrollment, inspect permissions and compare the enrolled public-key fingerprint with the client-generated fingerprint:

```bash
stat -c '%a %n' ~/.ssh ~/.ssh/authorized_keys
ssh-keygen -lf ~/.ssh/authorized_keys
```

Expected permissions are 700 and 600 respectively. Retry the independent key-only login. Do not publish actual fingerprints or disable password authentication while the test is failing.
