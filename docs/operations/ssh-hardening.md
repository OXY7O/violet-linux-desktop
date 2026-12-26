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

## Enrollment acceptance and hardening procedure

Host and enrolled key fingerprints matched; directory and file permissions were verified as 700 and 600. Independent key login: PASS (operator confirmation). Initial rejection is resolved. Server policy changes remain pending execution.

Keep the existing session and local console available. Back up the main configuration and confirm the drop-in Include is present in the global configuration before proceeding. Stop if the proposed drop-in already exists.

```bash
sudo cp -a /etc/ssh/sshd_config "/etc/ssh/sshd_config.backup-$(date +%Y%m%d-%H%M%S)"
sudo grep -inE '^[[:space:]]*Include' /etc/ssh/sshd_config
sudo install -d -m 755 /etc/ssh/sshd_config.d
sudo tee /etc/ssh/sshd_config.d/00-oxy7-hardening.conf >/dev/null <<'EOF'
# OXY7 - SSH Security Baseline
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitEmptyPasswords no
MaxAuthTries 3
LoginGraceTime 30
EOF
sudo sshd -t && sudo sshd -T | grep -Ei '^(permitrootlogin|pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|permitemptypasswords|maxauthtries|logingracetime) '
```

Confirm effective values match the intended policy before reloading. Review any Match blocks and earlier settings that could override the policy. Then run:

```bash
sudo sshd -t && sudo systemctl reload sshd
systemctl is-active sshd
```

Repeat the independent key-only login from a new client session. Check password authentication rejection using the example address:

```powershell
ssh -o PubkeyAuthentication=no -o PreferredAuthentications=password -o NumberOfPasswordPrompts=0 operator@192.0.2.10
```

Expect rejection with only publickey advertised. A client-side zero-prompt setting alone does not prove password authentication is disabled; verify the advertised methods and effective server configuration. **Conditional rollback only: do not execute the following commands after successful validation.** If a new session fails, roll back from the retained session:

```bash
sudo rm /etc/ssh/sshd_config.d/00-oxy7-hardening.conf
sudo sshd -t && sudo systemctl reload sshd
```

Rollback assumes the drop-in was newly created by this procedure. Local console and sudo passwords are unaffected. Final policy acceptance is pending runtime evidence.

## Runtime validation and rollback reconciliation

- Drop-in inclusion, syntax and intended effective global policy: PASS.
- Service reload and active state: PASS.
- Independent key-only login: PASS (client output).
- Password-only attempt: rejected with publickey as the advertised method (client output).
- Operator subsequently removed the drop-in and reloaded the service. Exact ordering of client tests relative to rollback is not independently established.
- Final policy persistence: PENDING. Recreate the same drop-in using the hardening procedure above, validate effective settings, reload, and repeat both independent client tests. Retain the drop-in after success and verify its presence. Do not execute rollback on success.
- Root login prohibition was verified in effective configuration, not by a root login attempt.

## Subsequent effective policy readback

The operator subsequently reported PermitRootLogin no, PubkeyAuthentication yes and PasswordAuthentication no. Effective policy readback: PASS for these controls. Final independent post-restoration client tests and reboot persistence remain to be confirmed.
