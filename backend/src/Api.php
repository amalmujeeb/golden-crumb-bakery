<?php
declare(strict_types=1);
namespace GoldenCrumb;

use PDO;
use Throwable;

final class Api {
    private static function db(): PDO {
        static $pdo;
        if (!$pdo) $pdo = new PDO('mysql:host=' . ($_ENV['DB_HOST'] ?? '127.0.0.1') . ';port=' . ($_ENV['DB_PORT'] ?? '3306') . ';dbname=' . ($_ENV['DB_NAME'] ?? 'golden_crumb_bakery') . ';charset=utf8mb4', $_ENV['DB_USER'] ?? 'root', $_ENV['DB_PASSWORD'] ?? '', [PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION,PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC]);
        return $pdo;
    }
    private static function json(int $status, array $data): never {
        http_response_code($status); header('Content-Type: application/json; charset=utf-8'); header('X-Content-Type-Options: nosniff'); echo json_encode($data, JSON_INVALID_UTF8_SUBSTITUTE); exit;
    }
    private static function body(): array { $d=json_decode(file_get_contents('php://input'),true); return is_array($d)?$d:[]; }
    private static function user(): ?array {
        if (session_status() !== PHP_SESSION_ACTIVE) { session_set_cookie_params(['httponly'=>true,'secure'=>(($_ENV['SESSION_SECURE']??'false')==='true'),'samesite'=>'Lax','path'=>'/']); session_start(); }
        if (!isset($_SESSION['uid'])) return null;
        $q=self::db()->prepare('SELECT id,name,email,phone,role FROM users WHERE id=? AND is_active=1'); $q->execute([$_SESSION['uid']]); return $q->fetch() ?: null;
    }
    private static function requireUser(?string $role=null): array { $u=self::user(); if(!$u) self::json(401,['error'=>'Authentication required']); if($role && $u['role']!==$role) self::json(403,['error'=>'Permission denied']); return $u; }
    public static function handle(): void {
        header('Access-Control-Allow-Origin: ' . ($_ENV['FRONTEND_URL'] ?? 'http://localhost:5173')); header('Access-Control-Allow-Credentials: true'); header('Access-Control-Allow-Headers: Content-Type, X-CSRF-Token, Idempotency-Key'); header('Access-Control-Allow-Methods: GET, POST, PATCH, DELETE, OPTIONS');
        if ($_SERVER['REQUEST_METHOD']==='OPTIONS') exit;
        $path=parse_url($_SERVER['REQUEST_URI'],PHP_URL_PATH); $path=preg_replace('#^/api#','',$path); $method=$_SERVER['REQUEST_METHOD'];
        try {
            if($method==='GET' && $path==='/products') { $q=self::db()->query('SELECT p.id,p.name,p.slug,p.description,p.price,p.stock,p.image_url,p.is_featured,c.name category FROM products p JOIN categories c ON c.id=p.category_id WHERE p.is_active=1 AND c.is_active=1 ORDER BY p.is_featured DESC,p.name'); self::json(200,['products'=>$q->fetchAll()]); }
            if($method==='POST' && $path==='/auth/register') { $b=self::body(); $name=trim($b['name']??''); $email=strtolower(trim($b['email']??'')); $password=$b['password']??''; if(strlen($name)<2||!filter_var($email,FILTER_VALIDATE_EMAIL)||strlen($password)<10) self::json(422,['error'=>'Enter a name, valid email, and password of at least 10 characters']); $q=self::db()->prepare('INSERT INTO users(name,email,phone,password_hash) VALUES(?,?,?,?)'); try{$q->execute([$name,$email,trim($b['phone']??''),password_hash($password,PASSWORD_DEFAULT)]);}catch(\PDOException $e){if($e->getCode()==='23000')self::json(409,['error'=>'An account with this email already exists']);throw $e;} self::json(201,['message'=>'Account created']); }
            if($method==='POST' && $path==='/auth/login') { $b=self::body(); $q=self::db()->prepare('SELECT id,password_hash,is_active FROM users WHERE email=?'); $q->execute([strtolower(trim($b['email']??''))]); $row=$q->fetch(); if(!$row||!$row['is_active']||!password_verify($b['password']??'',$row['password_hash'])) self::json(401,['error'=>'Email or password is incorrect']); session_regenerate_id(true); $_SESSION['uid']=$row['id']; $u=self::user(); self::json(200,['user'=>$u]); }
            if($method==='POST' && $path==='/auth/logout') { self::requireUser(); $_SESSION=[]; session_destroy(); self::json(200,['message'=>'Signed out']); }
            if($method==='GET' && $path==='/auth/me') self::json(200,['user'=>self::user()]);
            if($method==='POST' && $path==='/orders') self::checkout();
            if($method==='GET' && $path==='/orders') { $u=self::requireUser(); $q=self::db()->prepare('SELECT o.*,i.invoice_number FROM orders o LEFT JOIN invoices i ON i.order_id=o.id WHERE o.user_id=? ORDER BY o.created_at DESC'); $q->execute([$u['id']]); self::json(200,['orders'=>$q->fetchAll()]); }
            if(preg_match('#^/invoices/(\d+)$#',$path,$m) && $method==='GET') self::invoice((int)$m[1]);
            self::json(404,['error'=>'Endpoint not found']);
        } catch(Throwable $e) { error_log((string)$e); self::json(500,['error'=>'The request could not be completed']); }
    }
    private static function checkout(): never {
        $u=self::requireUser(); $b=self::body(); $items=$b['items']??[]; $address=trim($b['delivery_address']??''); $phone=trim($b['contact_phone']??'');
        if(!is_array($items)||!count($items)||strlen($address)<8||strlen($phone)<7||($b['payment_method']??'cash_on_delivery')!=='cash_on_delivery') self::json(422,['error'=>'Provide cart items, a complete delivery address, phone number, and Cash on Delivery']);
        $pdo=self::db(); $pdo->beginTransaction();
        try {
            $idem=substr($_SERVER['HTTP_IDEMPOTENCY_KEY']??'',0,100); if($idem!==''){ $s=$pdo->prepare('SELECT id FROM orders WHERE idempotency_key=?'); $s->execute([$idem]); if($old=$s->fetch()){ $pdo->commit(); self::json(200,['order_id'=>$old['id'],'message'=>'Order already received']); } }
            $subtotal=0.0; $lines=[];
            foreach($items as $item){$pid=(int)($item['product_id']??0);$qty=(int)($item['quantity']??0);if($pid<1||$qty<1||$qty>50)throw new \RuntimeException('Invalid basket quantities');$q=$pdo->prepare('SELECT id,name,price,stock FROM products WHERE id=? AND is_active=1 FOR UPDATE');$q->execute([$pid]);$p=$q->fetch();if(!$p||$p['stock']<$qty)throw new \DomainException('One or more products are unavailable in the requested quantity');$p['quantity']=$qty;$p['line_total']=(float)$p['price']*$qty;$subtotal+=$p['line_total'];$lines[]=$p;}
            $fee=$subtotal>=5000?0:350;$total=$subtotal+$fee;
            $q=$pdo->prepare("INSERT INTO orders(user_id,subtotal,delivery_fee,total,delivery_address,contact_phone,notes,idempotency_key) VALUES(?,?,?,?,?,?,?,NULLIF(?,''))");$q->execute([$u['id'],$subtotal,$fee,$total,$address,$phone,trim($b['notes']??''),$idem]);$oid=(int)$pdo->lastInsertId();
            $line=$pdo->prepare('INSERT INTO order_items(order_id,product_id,product_name,quantity,unit_price,line_total) VALUES(?,?,?,?,?,?)');$stock=$pdo->prepare('UPDATE products SET stock=stock-? WHERE id=?');foreach($lines as $p){$line->execute([$oid,$p['id'],$p['name'],$p['quantity'],$p['price'],$p['line_total']]);$stock->execute([$p['quantity'],$p['id']]);}
            $pdo->prepare("INSERT INTO payments(order_id,amount) VALUES(?,?)")->execute([$oid,$total]);$number='INV-'.date('Y').'-'.str_pad((string)$oid,6,'0',STR_PAD_LEFT);$pdo->prepare('INSERT INTO invoices(order_id,invoice_number) VALUES(?,?)')->execute([$oid,$number]);$pdo->commit();self::json(201,['order_id'=>$oid,'invoice_number'=>$number,'subtotal'=>$subtotal,'delivery_fee'=>$fee,'total'=>$total,'message'=>'Order placed']);
        } catch(\DomainException $e){$pdo->rollBack();self::json(409,['error'=>$e->getMessage()]);}catch(\Throwable $e){$pdo->rollBack();throw $e;}
    }
    private static function invoice(int $id): never {
        $u=self::requireUser();$pdo=self::db();$sql='SELECT i.invoice_number,i.issued_at,o.*,u.name customer_name,u.email FROM invoices i JOIN orders o ON o.id=i.order_id JOIN users u ON u.id=o.user_id WHERE o.id=?';$q=$pdo->prepare($sql);$q->execute([$id]);$order=$q->fetch();if(!$order||($u['role']!=='admin'&&(int)$order['user_id']!==(int)$u['id']))self::json(404,['error'=>'Invoice not found']);$q=$pdo->prepare('SELECT product_name,quantity,unit_price,line_total FROM order_items WHERE order_id=?');$q->execute([$id]);$lines=$q->fetchAll();
        if(!class_exists(\Dompdf\Dompdf::class))self::json(503,['error'=>'PDF service is not installed; run composer install']);$h=htmlspecialchars($order['invoice_number'],ENT_QUOTES,'UTF-8');$rows='';foreach($lines as $x)$rows.='<tr><td>'.htmlspecialchars($x['product_name'],ENT_QUOTES,'UTF-8').'</td><td>'.$x['quantity'].'</td><td>'.number_format((float)$x['unit_price'],2).'</td><td>'.number_format((float)$x['line_total'],2).'</td></tr>';$html='<h1>GOLDEN CRUMB</h1><p>Freshly baked, thoughtfully made</p><hr><h2>Invoice '.$h.'</h2><p>Customer: '.htmlspecialchars($order['customer_name'],ENT_QUOTES,'UTF-8').'<br>Email: '.htmlspecialchars($order['email'],ENT_QUOTES,'UTF-8').'<br>Delivery: '.nl2br(htmlspecialchars($order['delivery_address'],ENT_QUOTES,'UTF-8')).'<br>Order #'.$id.' · '.htmlspecialchars($order['issued_at']).'</p><table width="100%" cellspacing="0" cellpadding="8" border="1"><tr><th>Item</th><th>Qty</th><th>Unit price</th><th>Total</th></tr>'.$rows.'</table><p>Subtotal: '.number_format((float)$order['subtotal'],2).'<br>Delivery: '.number_format((float)$order['delivery_fee'],2).'<br><b>Total: '.number_format((float)$order['total'],2).'</b><br>Payment: Cash on Delivery ('.htmlspecialchars($order['status']).')</p>';$pdf=new \Dompdf\Dompdf();$pdf->loadHtml($html);$pdf->setPaper('A4');$pdf->render();header('Content-Type: application/pdf');header('Content-Disposition: attachment; filename="'.$h.'.pdf"');echo $pdf->output();exit;
    }
}
