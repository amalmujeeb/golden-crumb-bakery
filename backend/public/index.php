<?php
declare(strict_types=1);
require dirname(__DIR__) . '/vendor/autoload.php';
(Dotenv\Dotenv::createImmutable(dirname(__DIR__, 2)))->safeLoad();
require dirname(__DIR__) . '/src/Api.php';
GoldenCrumb\Api::handle();
