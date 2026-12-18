# Module: insecure defaults

Full module of the codeguard route for finding insecure defaults in code, configuration and infrastructure definitions. Load when the task is an insecure-defaults audit; the compact table lives in [codeguard.md](codeguard.md). A candidate is not a finding until the refute-trace confirms it.

## Two shapes, judged differently

- Configurable: a lookup with a fallback (`env.get('K', 'x')`). Only a bug if the app runs with it. `env['K']` crashes instead, so it is fine.
- Unconditional: insecure as written, no configuration anywhere. About half of findings. A missing env var is not grounds to refute one.

## Six categories

### Fallback secrets

Report when: a default value supplied when the env var is absent feeds signing, encryption, session or token machinery.
Skip when: defaults generated per-boot at random; values used only as cache keys or correlation ids.
The decisive question is not whether a literal exists, it is whether the app runs with it: `env.get(X, Y)` runs, `env[X]` crashes. That difference is the whole finding.

Vulnerable (Python, JWT signing runs with a known secret when the variable is missing; tokens become forgeable):

```python
SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-123')

def create_token(user_id):
    return jwt.encode({'user_id': user_id}, SECRET_KEY, algorithm='HS256')
```

Vulnerable (JavaScript, database accepts a hardcoded password in production if the variable is missing):

```javascript
const DB_PASSWORD = process.env.DB_PASSWORD || 'admin123';

const pool = new Pool({
  user: 'admin',
  password: DB_PASSWORD,
  database: 'production'
});
```

Vulnerable (Ruby, session encryption keyed by a known fallback):

```ruby
Rails.application.credentials.secret_key_base =
  ENV.fetch('SECRET_KEY_BASE', 'fallback-secret-base')
```

Secure: fail-secure crash or explicit validation.

```python
SECRET_KEY = os.environ['SECRET_KEY']
```

```javascript
if (!process.env.DB_PASSWORD) {
  throw new Error('DB_PASSWORD environment variable required');
}
const DB_PASSWORD = process.env.DB_PASSWORD;
```

Test fixtures clearly scoped to tests are fine.

### Default credentials

Report when: a credential literal a running deployment can authenticate with, including seeded accounts created on first boot.
Skip when: accounts created disabled or with a forced-reset flag; credentials in docs, READMEs and fixture files.
A credential in prose is a credential nobody can use; a credential in `bootstrap_admin()` is a login.

Vulnerable (default admin account created on first run with known credentials):

```python
def bootstrap_admin():
    if not User.query.filter_by(role='admin').first():
        admin = User(
            username='admin',
            password=hash_password('admin123'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
```

Vulnerable (test API key reaches production when the variable is missing):

```javascript
const STRIPE_API_KEY = process.env.STRIPE_KEY || 'sk_tes...';

const stripe = require('stripe')(STRIPE_API_KEY);
```

Vulnerable (hardcoded database credentials as fallback):

```java
private static final String DB_URL = System.getenv().getOrDefault(
    "DATABASE_URL",
    "postgresql://admin:password@localhost:5432/prod"
);
```

Secure: the account is created only from required environment values.

```python
username = os.environ['ADMIN_USERNAME']
password = os.environ['ADMIN_PASSWORD']
```

### Fail-open security switches

Report when: the value taken when configuration is absent disables a security control. The insecure state is the unconfigured state.
Skip when: switches whose unconfigured value is the secure one; flags read but never consulted at the enforcement point.
Read the default, not the flag name: `REQUIRE_AUTH` defaulting to `'false'` requires nothing.

Vulnerable (authentication skipped when the variable is missing):

```python
REQUIRE_AUTH = os.getenv('REQUIRE_AUTH', 'false').lower() == 'true'

@app.before_request
def check_auth():
    if not REQUIRE_AUTH:
        return
```

Vulnerable (CORS allows any origin by default):

```javascript
const allowedOrigins = process.env.ALLOWED_ORIGINS || '*';

app.use(cors({ origin: allowedOrigins }));
```

Vulnerable (debug mode with stack traces on by default):

```python
DEBUG = os.getenv('DEBUG', 'true').lower() != 'false'
```

Secure: require explicit configuration or crash.

```python
REQUIRE_AUTH = os.environ['REQUIRE_AUTH'].lower() == 'true'
```

```javascript
if (!process.env.ALLOWED_ORIGINS) {
  throw new Error('ALLOWED_ORIGINS must be configured');
}
const allowedOrigins = process.env.ALLOWED_ORIGINS.split(',');
```

### Weak crypto

Report when: a broken or non-cryptographic primitive stands in for a security-relevant one: password hashing, token generation, encryption, signature verification.
Skip when: checksums, ETags, cache keys, deduplication hashes, test vectors, non-security shuffling.
The algorithm alone is never the finding. `hashlib.md5` over a cache key is fine; the same call over a password is not. Trace to the use site before filing.

Vulnerable (MD5 for passwords, DES-ECB for data, SHA1 for signature verification):

```python
def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()
```

```java
Cipher cipher = Cipher.getInstance("DES/ECB/PKCS5Padding");
```

```javascript
const hmac = crypto.createHmac('sha1', WEBHOOK_SECRET);
```

Secure:

```python
return bcrypt.hashpw(password.encode(), bcrypt.gensalt())
```

```java
Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
```

### Permissive access

Report when: access is granted to a party who should not have it, either as the hardcoded value or as the unconfigured fallback. Both count; most real cases are hardcoded, with no configuration involved at all.
Skip when: deliberate public endpoints with a stated reason; local-only dev servers; permissiveness already gated by an outer authorization layer at the same trust boundary.
Ask who gains access, not how wide the value looks. `0o644` on a CDN asset is correct; `0o666` on a key file is not.

Vulnerable (world-writable file, public bucket, wildcard CORS with credentials):

```python
fd = os.open(path, os.O_CREAT | os.O_WRONLY, 0o666)
```

```python
bucket = s3.create_bucket(
    Bucket=name,
    ACL='public-read'
)
```

```python
response.headers['Access-Control-Allow-Origin'] = '*'
response.headers['Access-Control-Allow-Credentials'] = 'true'
```

Secure: restrictive default, explicit public opt-in with a stated reason.

```python
acl = 'public-read' if public else 'private'
if public:
    logger.warning(f'Creating PUBLIC bucket: {name}')
bucket = s3.create_bucket(Bucket=name, ACL=acl)
```

### Debug leakage

Report when: an internal detail reaches a response, a listening port, or a log a lower-privileged party can read, whether gated by a flag that defaults to on or simply unconditional. The finding needs both halves: enabled-by-default and an exposure path. A verbose logger writing to a root-only file is neither.
Skip when: log-verbosity-only flags with no user-facing output; debug servers bound to loopback and off by default.

Vulnerable (stack traces in API responses, introspection on in production, SQL errors returned to users):

```python
@app.errorhandler(Exception)
def handle_error(error):
    return jsonify({
        'error': str(error),
        'traceback': traceback.format_exc()
    }), 500
```

```javascript
const server = new ApolloServer({
  typeDefs,
  resolvers,
  introspection: true,
  playground: true
});
```

```java
catch (SQLException e) {
    return ResponseEntity.status(500).body(
        "Database error: " + e.getMessage()
    );
}
```

Secure: full details to logs, generic message to the user, environment-aware flags.

```python
@app.errorhandler(Exception)
def handle_error(error):
    logger.exception('Request failed', exc_info=error)
    return jsonify({'error': 'Internal server error'}), 500
```

```javascript
introspection: process.env.NODE_ENV !== 'production',
playground: process.env.NODE_ENV !== 'production'
```

## Refute-trace

Start assuming the candidate is refuted and stop at the first step that kills it; each step must kill it or the next applies:

1. Is the file reachable in production?
2. Is the insecure value the one that runs? Configurable only: does the secure path run instead?
3. Is the value actually insecure?
4. Does it reach a security decision? Cite the sink.
5. Does deployment always supply the variable? Configurable only, and no answer refutes: every manifest setting it lowers severity, none is the critical case, a partial or undetermined answer counts as reachable.

Incomplete trace = refuted.

## Coverage

Seed patterns are a floor, not the search. Derive patterns from the detected stack: `ENV.fetch`, `System.getProperty(k, d)`, `${VAR:-default}`, `default =` in HCL, `ENV` in Dockerfile, `getenv` and `os.environ.get` in Python, `process.env.X ||` and `??` on env reads in JavaScript. Report derived coverage gaps next to findings.

## Fix policy

The fix is never "add a comment": make the secure path the default, validate at the boundary, reject dangerous combinations, remove the footgun instead of documenting it.

## Workflow

Sweep the target per category: the scanners in `scripts/` plus the patterns above collect candidates. Then run the refute-trace per candidate. Then report: category, file, line, shape (configurable or unconditional), sink, severity, fix. A clean sweep is a real result, not proof of absence: say so.
