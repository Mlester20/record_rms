<?php
use PHPMailer\PHPMailer\PHPMailer;
use PHPMailer\PHPMailer\Exception;

require 'PHPMailer/Exception.php';
require 'PHPMailer/PHPMailer.php';
require 'PHPMailer/SMTP.php';

session_start();

if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $action = $_POST["action"];

    if ($action === "send_otp") {
        $email = $_POST["email"];
        $otp = rand(100000, 999999);

        $_SESSION["otp"] = $otp;
        $_SESSION["otp_expiry"] = time() + 300; // 5 mins validity

        $mail = new PHPMailer(true);
        try {
            // SMTP Config
            $mail->isSMTP();
            $mail->Host = "smtp.gmail.com";
            $mail->SMTPAuth = true;
            $mail->Username = "yourgmail@gmail.com"; // 🔧 Replace with your email
            $mail->Password = "your_app_password_here"; // 🔧 Replace with your App Password
            $mail->SMTPSecure = PHPMailer::ENCRYPTION_STARTTLS;
            $mail->Port = 587;

            // Email content
            $mail->setFrom("yourgmail@gmail.com", "DigitAS");
            $mail->addAddress($email);
            $mail->isHTML(true);
            $mail->Subject = "DigitAS OTP Verification";
            $mail->Body = "<p>Your OTP for password change is: <b>$otp</b></p>
                           <p>This code will expire in 5 minutes.</p>";

            $mail->send();
            echo json_encode(["status" => "success", "message" => "OTP sent successfully!"]);
        } catch (Exception $e) {
            echo json_encode(["status" => "error", "message" => "Mailer Error: {$mail->ErrorInfo}"]);
        }
        exit;
    }

    if ($action === "verify_and_update") {
        $oldID = $_POST["oldID"];
        $oldPassword = $_POST["oldPassword"];
        $newID = $_POST["newID"];
        $newPassword = $_POST["newPassword"];
        $enteredOTP = $_POST["otp"];

        // Check OTP
        if (!isset($_SESSION["otp"]) || time() > $_SESSION["otp_expiry"]) {
            echo json_encode(["status" => "error", "message" => "OTP expired. Please request again."]);
            exit;
        }

        if ($enteredOTP != $_SESSION["otp"]) {
            echo json_encode(["status" => "error", "message" => "Invalid OTP."]);
            exit;
        }

        // For demo, use JSON file for credentials (replace with DB in real setup)
        $file = "credentials.json";

        if (!file_exists($file)) {
            file_put_contents($file, json_encode(["idAdmin" => "admin", "password" => "admin123"]));
        }

        $data = json_decode(file_get_contents($file), true);

        if ($oldID !== $data["idAdmin"] || $oldPassword !== $data["password"]) {
            echo json_encode(["status" => "error", "message" => "Old credentials incorrect."]);
            exit;
        }

        // Update credentials
        $data["idAdmin"] = $newID;
        $data["password"] = $newPassword;
        file_put_contents($file, json_encode($data));

        unset($_SESSION["otp"]);
        echo json_encode(["status" => "success", "message" => "Credentials updated successfully!"]);
        exit;
    }
}
?>

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Change Admin Credentials - DigitAS</title>
  <link href="https://fonts.googleapis.com/icon?family=Material+Icons" rel="stylesheet">
  <link href="design.css" rel="stylesheet">
  <style>
    /* (Your existing CSS from your code — keep it exactly the same) */
  </style>
</head>
<body>
  <a href="dashboard.html" class="back-header">
    <i class="material-icons">arrow_back</i>
    <h2>Back to Dashboard</h2>
  </a>

  <main class="main-content">
    <h2>Change Admin Credentials</h2>

    <p id="message" class="message"></p>

    <form id="credentialsForm">
      <div class="form-section">
        <div class="form-section-title">Current Credentials</div>
        <label>Old Username:</label>
        <input type="text" id="oldID" required>
        <label>Old Password:</label>
        <input type="password" id="oldPassword" required>
      </div>

      <div class="form-section">
        <div class="form-section-title">New Credentials</div>
        <label>New Username:</label>
        <input type="text" id="newID" required>
        <label>New Password:</label>
        <input type="password" id="newPassword" required>
      </div>

      <div class="form-section">
        <div class="form-section-title">Verification</div>
        <label>Email for OTP:</label>
        <input type="text" id="otpEmail" required>
        <button type="button" class="btn-submit" id="requestOTP">Send OTP</button>
        <button type="button" class="btn-submit btn-cancel" onclick="window.history.back()">Cancel</button>

        <label style="margin-top: 20px;">Enter OTP:</label>
        <input type="text" id="otp" disabled>
        <button type="button" class="btn-submit" id="updateCredentials" disabled>Update Password</button>
      </div>
    </form>
  </main>

  <script>
    const messageBox = document.getElementById("message");

    function showMessage(msg, type = "success") {
      messageBox.textContent = msg;
      messageBox.className = `message ${type}`;
      messageBox.style.display = "block";
    }

    document.getElementById("requestOTP").addEventListener("click", () => {
      const email = document.getElementById("otpEmail").value;

      fetch("change_credentials.php", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({ action: "send_otp", email })
      })
      .then(res => res.json())
      .then(data => {
        if (data.status === "success") {
          showMessage(data.message, "success");
          document.getElementById("otp").disabled = false;
          document.getElementById("updateCredentials").disabled = false;
        } else {
          showMessage(data.message, "error");
        }
      });
    });

    document.getElementById("updateCredentials").addEventListener("click", () => {
      const formData = new URLSearchParams({
        action: "verify_and_update",
        oldID: document.getElementById("oldID").value,
        oldPassword: document.getElementById("oldPassword").value,
        newID: document.getElementById("newID").value,
        newPassword: document.getElementById("newPassword").value,
        otp: document.getElementById("otp").value
      });

      fetch("change_credentials.php", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: formData
      })
      .then(res => res.json())
      .then(data => {
        if (data.status === "success") {
          showMessage(data.message, "success");
          setTimeout(() => window.location.href = "dashboard.html", 2000);
        } else {
          showMessage(data.message, "error");
        }
      });
    });
  </script>
</body>
</html>
