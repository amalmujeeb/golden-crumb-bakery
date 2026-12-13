# Local installation

1. Install PHP 8.1+, enable `pdo_mysql`, and install Composer 2, MySQL 8 and Node.js 20.
2. Create the schema by importing `database.sql` into MySQL.
3. Copy the root `.env.example` to `.env`; configure DB credentials. SMTP variables can remain unset for local development.
4. Run `composer install` from `backend/`.
5. Run the backend with `php -S localhost:8000 -t public` from `backend/`.
6. Set `VITE_API_URL=http://localhost:8000/api` in `frontend/.env.local`.
7. Run `npm install` and `npm run dev` from `frontend/`; open the Vite URL.

## Bootstrap an administrator

Public sign-up deliberately cannot select an admin role. Create the first administrator from a secured machine after setting up the database: generate a hash with `php -r "echo password_hash('replace-with-a-long-random-password', PASSWORD_DEFAULT), PHP_EOL;"`, then insert the account using a prepared query into `users(name,email,password_hash,role)` with role `admin`. Replace the example password before running the command, do not put it in shell history, and require the administrator to change it through a controlled operational process. Restrict database access and remove temporary access after setup.

SMTP uses PHPMailer. Set `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, and `SMTP_FROM` in `.env`. The sample sender is `lolitaademo@gmail.com`; it requires an app password issued by its account owner. No credentials are included.
