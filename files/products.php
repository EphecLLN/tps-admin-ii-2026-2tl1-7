<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Catalogue WoodyToys</title>
  <style>
    table, th, td { padding:10px; border:1px solid black; border-collapse:collapse; }
  </style>
</head>
<body>
<h1>Catalogue WoodyToys</h1>

<?php
$dbname = getenv('MARIADB_DATABASE');
$dbuser = getenv('MARIADB_USER');
$dbpass = getenv('MARIADB_PASSWORD');
$dbhost = getenv('MARIADB_HOST');

$connect = mysqli_connect($dbhost, $dbuser, $dbpass) or die("Unable to connect to '$dbhost'");
mysqli_select_db($connect, $dbname) or die("Could not open the database '$dbname'");
$result = mysqli_query($connect, "SELECT id, product_name, product_price FROM products");
?>

<table>
<tr><th>Numéro</th><th>Descriptif</th><th>Prix</th></tr>
<?php
while ($row = mysqli_fetch_array($result)) {
  printf("<tr><td>%s</td><td>%s</td><td>%s</td></tr>", $row[0], $row[1], $row[2]);
}
?>
</table>

</body>
</html>
