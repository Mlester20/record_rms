-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Nov 11, 2025 at 12:20 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `record_rms`
--

-- --------------------------------------------------------

--
-- Table structure for table `audit_logs`
--

CREATE TABLE `audit_logs` (
  `id` int(11) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `action` varchar(255) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `timestamp` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `documents`
--

CREATE TABLE `documents` (
  `id` int(11) NOT NULL,
  `filename` varchar(255) DEFAULT NULL,
  `subject` varchar(255) DEFAULT NULL,
  `doc_type` varchar(100) DEFAULT NULL,
  `storage_path` text DEFAULT NULL,
  `content` longtext DEFAULT NULL,
  `uploaded_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `category` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `documents`
--

INSERT INTO `documents` (`id`, `filename`, `subject`, `doc_type`, `storage_path`, `content`, `uploaded_at`, `category`) VALUES
(1, 'Restricted_Pa_No._285.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Pa_No._285.pdf', NULL, '2025-11-11 08:00:48', 'Restricted'),
(2, 'Restricted_sant_No._285.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_sant_No._285.pdf', NULL, '2025-11-11 08:00:48', 'Restricted'),
(3, 'Restricted_san_No._285.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_san_No._285.pdf', NULL, '2025-11-11 08:00:48', 'Restricted'),
(4, 'Restricted_san_No._285_1.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_san_No._285_1.pdf', NULL, '2025-11-11 08:00:48', 'Restricted'),
(5, 'Restricted_scanned_20251020_145343.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_scanned_20251020_145343.png', NULL, '2025-11-11 08:00:52', 'Restricted'),
(6, 'Restricted_scanned_20251021_145924.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_scanned_20251021_145924.png', NULL, '2025-11-11 08:00:53', 'Restricted'),
(7, 'Restricted_scan_20251020_144651.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_scan_20251020_144651.png', NULL, '2025-11-11 08:00:54', 'Restricted'),
(8, 'Restricted_Restricted_a_COMMISSION_ON_HIGHER_EDUCATION_No._124.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_a_COMMISSION_ON_HIGHER_EDUCATION_No._124.pdf', NULL, '2025-11-11 08:38:21', 'Restricted'),
(9, 'Restricted_Restricted_COMMISSION_ON_HIGHER_EDUCATION_No._02.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_COMMISSION_ON_HIGHER_EDUCATION_No._02.pdf', NULL, '2025-11-11 08:38:22', 'Restricted'),
(10, 'Restricted_Restricted_Pa_No._285.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_Pa_No._285.pdf', NULL, '2025-11-11 08:38:23', 'Restricted'),
(11, 'Restricted_Restricted_sant_No._285.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_sant_No._285.pdf', NULL, '2025-11-11 08:38:24', 'Restricted'),
(12, 'Restricted_Restricted_san_No._285.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_san_No._285.pdf', NULL, '2025-11-11 08:38:25', 'Restricted'),
(13, 'Restricted_Restricted_san_No._285_1.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_san_No._285_1.pdf', NULL, '2025-11-11 08:38:26', 'Restricted'),
(14, 'Restricted_Restricted_scanned_20251020_145343.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_scanned_20251020_145343.png', NULL, '2025-11-11 08:38:26', 'Restricted'),
(15, 'Restricted_Restricted_scanned_20251021_145924.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_scanned_20251021_145924.png', NULL, '2025-11-11 08:38:27', 'Restricted'),
(16, 'Restricted_Restricted_scan_20251020_144651.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_scan_20251020_144651.png', NULL, '2025-11-11 08:38:28', 'Restricted'),
(17, 'Restricted_Restricted_Scan_20251023.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Restricted_Restricted_Scan_20251023.png', NULL, '2025-11-11 08:38:30', 'Restricted'),
(18, 'Faculty_certificate.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Faculty\\Faculty_certificate.png', NULL, '2025-11-11 08:40:27', 'Faculty'),
(19, 'INSTITUTE_OF_INFORMATION_AND_COMMUNICATION_2025-11-11_Faculty_certificate.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Faculty\\INSTITUTE_OF_INFORMATION_AND_COMMUNICATION_2025-11-11_Faculty_certificate.png', NULL, '2025-11-11 08:54:14', 'Faculty'),
(20, 'certificate_of_appreciation_meg_digital_2025-11-11_INSTITUTE_OF_INFORMATION_AND_COMMUNICATION_2025-11-11_Faculty_certificate.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\External Documents\\certificate_of_appreciation_meg_digital_2025-11-11_INSTITUTE_OF_INFORMATION_AND_COMMUNICATION_2025-11-11_Faculty_certificate.png', NULL, '2025-11-11 09:00:27', 'External Documents'),
(21, 'Unknown_Unknown_2025-11-11_Restricted_Restricted_sant_No._285.pdf', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Internal Documents\\Unknown_Unknown_2025-11-11_Restricted_Restricted_sant_No._285.pdf', NULL, '2025-11-11 09:02:55', 'Internal Documents'),
(22, 'Memo_Document_Preparation_Receipt_2025-11-11_Restricted_Restricted_scan_20251020_144651.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Internal Documents\\Memo_Document_Preparation_Receipt_2025-11-11_Restricted_Restricted_scan_20251020_144651.png', NULL, '2025-11-11 09:02:57', 'Internal Documents'),
(23, 'Memorandum_Call_Submission_R_D_Center_Accomplishment_Report_2025-11-11_2nd call submission r&d.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Internal Documents\\Memorandum_Call_Submission_R_D_Center_Accomplishment_Report_2025-11-11_2nd call submission r&d.png', NULL, '2025-11-11 09:07:25', 'Internal Documents'),
(24, 'Memorandum_Academic_Audit_Schedule_2025-11-11_academic audit.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Internal Documents\\Memorandum_Academic_Audit_Schedule_2025-11-11_academic audit.png', NULL, '2025-11-11 09:23:21', 'Internal Documents'),
(25, 'Memorandum_Special_Joint_Meeting_University_Councils_2025-11-11_Adcu meeting.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Internal Documents\\Memorandum_Special_Joint_Meeting_University_Councils_2025-11-11_Adcu meeting.png', NULL, '2025-11-11 09:23:24', 'Internal Documents'),
(26, 'Memorandum_Annual_Report_Submission_Guidelines_2025-11-11_ANNual report.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Internal Documents\\Memorandum_Annual_Report_Submission_Guidelines_2025-11-11_ANNual report.png', NULL, '2025-11-11 09:24:31', 'Internal Documents'),
(27, 'Document_Document_2025-11-11_aom no 16.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_aom no 16.png', NULL, '2025-11-11 10:17:11', 'Restricted'),
(28, 'Document_Document_2025-11-11_aom no 6.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_aom no 6.png', NULL, '2025-11-11 10:17:15', 'Restricted'),
(29, 'Document_Document_2025-11-11_aom no 7.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_aom no 7.png', NULL, '2025-11-11 10:17:18', 'Restricted'),
(30, 'Document_Document_2025-11-11_AOM No. 5, s. 2023.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_AOM No. 5, s. 2023.png', NULL, '2025-11-11 10:17:22', 'Restricted'),
(31, 'Document_Document_2025-11-11_AOM No.5, s. 2023.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_AOM No.5, s. 2023.png', NULL, '2025-11-11 10:17:27', 'Restricted'),
(32, 'Document_Document_2025-11-11_aom no.6.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_aom no.6.png', NULL, '2025-11-11 10:17:30', 'Restricted'),
(33, 'Document_Document_2025-11-11_attend training.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_attend training.png', NULL, '2025-11-11 10:17:33', 'Restricted'),
(34, 'Document_Document_2025-11-11_attendance to int_l scientific conference.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_attendance to int_l scientific conference.png', NULL, '2025-11-11 10:17:36', 'Restricted'),
(35, 'Document_Document_2025-11-11_benchmarking.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_benchmarking.png', NULL, '2025-11-11 10:17:38', 'Restricted'),
(36, 'Document_Document_2025-11-11_cmo no.15, s. 2019.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_cmo no.15, s. 2019.png', NULL, '2025-11-11 10:17:42', 'Restricted'),
(37, 'Document_Document_2025-11-11_cmo no.63, 2023.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_cmo no.63, 2023.png', NULL, '2025-11-11 10:17:46', 'Restricted'),
(38, 'Document_Document_2025-11-11_coa audit.png', NULL, NULL, 'C:\\xampp\\Record Folder_sorted\\Restricted\\Document_Document_2025-11-11_coa audit.png', NULL, '2025-11-11 10:17:48', 'Restricted');

-- --------------------------------------------------------

--
-- Table structure for table `notifications`
--

CREATE TABLE `notifications` (
  `id` int(11) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `message` text DEFAULT NULL,
  `is_read` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(100) DEFAULT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `name` varchar(255) DEFAULT NULL,
  `role` enum('admin','user') DEFAULT 'user',
  `avatar` varchar(255) DEFAULT NULL,
  `otp_code` varchar(10) DEFAULT NULL,
  `otp_expiry` datetime DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `email`, `password`, `name`, `role`, `avatar`, `otp_code`, `otp_expiry`, `created_at`) VALUES
(1, 'admin', 'admin@example.com', 'admin123', NULL, 'admin', NULL, NULL, NULL, '2025-11-06 16:31:59'),
(2, NULL, 'admin@gmail.com', '1234', 'Admin', 'user', NULL, NULL, NULL, '2025-11-06 16:42:25');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `audit_logs`
--
ALTER TABLE `audit_logs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `documents`
--
ALTER TABLE `documents`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `notifications`
--
ALTER TABLE `notifications`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `audit_logs`
--
ALTER TABLE `audit_logs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `documents`
--
ALTER TABLE `documents`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=39;

--
-- AUTO_INCREMENT for table `notifications`
--
ALTER TABLE `notifications`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `audit_logs`
--
ALTER TABLE `audit_logs`
  ADD CONSTRAINT `audit_logs_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Constraints for table `notifications`
--
ALTER TABLE `notifications`
  ADD CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
