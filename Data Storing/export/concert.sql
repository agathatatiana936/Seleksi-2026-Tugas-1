/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.6.23-MariaDB, for debian-linux-gnu (x86_64)
--
-- Host: localhost    Database: concert_archive
-- ------------------------------------------------------
-- Server version	10.6.23-MariaDB-0ubuntu0.22.04.1

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `artist`
--

DROP TABLE IF EXISTS `artist`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `artist` (
  `artist_id` varchar(64) NOT NULL,
  `artist_name` varchar(255) NOT NULL,
  PRIMARY KEY (`artist_id`),
  UNIQUE KEY `uk_artist_name` (`artist_name`),
  CONSTRAINT `chk_artist_name_not_blank` CHECK (trim(`artist_name`) <> '')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `artist`
--

LOCK TABLES `artist` WRITE;
/*!40000 ALTER TABLE `artist` DISABLE KEYS */;
INSERT INTO `artist` VALUES ('artist_b9c83d1e156b29fbf522','Dead & Company');
/*!40000 ALTER TABLE `artist` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `collection`
--

DROP TABLE IF EXISTS `collection`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `collection` (
  `collection_id` varchar(64) NOT NULL,
  `collection_identifier` varchar(255) NOT NULL,
  `collection_name` varchar(255) NOT NULL,
  `source_url` varchar(512) NOT NULL,
  PRIMARY KEY (`collection_id`),
  UNIQUE KEY `uk_collection_identifier` (`collection_identifier`),
  UNIQUE KEY `uk_collection_source_url` (`source_url`),
  CONSTRAINT `chk_collection_identifier_not_blank` CHECK (trim(`collection_identifier`) <> ''),
  CONSTRAINT `chk_collection_name_not_blank` CHECK (trim(`collection_name`) <> ''),
  CONSTRAINT `chk_collection_source_url` CHECK (`source_url` like 'https://archive.org/details/%')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `collection`
--

LOCK TABLES `collection` WRITE;
/*!40000 ALTER TABLE `collection` DISABLE KEYS */;
INSERT INTO `collection` VALUES ('collection_50e65e0567fa69f2d209','DeadAndCompany','Dead & Company','https://archive.org/details/DeadAndCompany');
/*!40000 ALTER TABLE `collection` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_collection_url_bi`
BEFORE INSERT ON `collection`
FOR EACH ROW
BEGIN
    IF NEW.source_url <>
        CONCAT(
            'https://archive.org/details/',
            NEW.collection_identifier
        )
    THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'source_url collection tidak sesuai collection_identifier.';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_collection_url_bu`
BEFORE UPDATE ON `collection`
FOR EACH ROW
BEGIN
    IF NEW.source_url <>
        CONCAT(
            'https://archive.org/details/',
            NEW.collection_identifier
        )
    THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'source_url collection tidak sesuai collection_identifier.';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `concert`
--

DROP TABLE IF EXISTS `concert`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `concert` (
  `concert_id` varchar(64) NOT NULL,
  `artist_id` varchar(64) NOT NULL,
  `venue_id` varchar(64) NOT NULL,
  `event_date` date NOT NULL,
  PRIMARY KEY (`concert_id`),
  UNIQUE KEY `uk_concert_natural` (`artist_id`,`venue_id`,`event_date`),
  KEY `idx_concert_artist_id` (`artist_id`),
  KEY `idx_concert_venue_id` (`venue_id`),
  KEY `idx_concert_event_date` (`event_date`),
  CONSTRAINT `fk_concert_artist` FOREIGN KEY (`artist_id`) REFERENCES `artist` (`artist_id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_concert_venue` FOREIGN KEY (`venue_id`) REFERENCES `venue` (`venue_id`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `concert`
--

LOCK TABLES `concert` WRITE;
/*!40000 ALTER TABLE `concert` DISABLE KEYS */;
INSERT INTO `concert` VALUES ('concert_40f8b4f101432393e54c','artist_b9c83d1e156b29fbf522','venue_0834e967c516530875c2','2021-09-02'),('concert_0a21675be0bf584cd8b6','artist_b9c83d1e156b29fbf522','venue_0834e967c516530875c2','2021-09-03'),('concert_e6e61698cc17601fcfef','artist_b9c83d1e156b29fbf522','venue_1e1d3b9a474f83d8593e','2016-06-21'),('concert_0cf8a4fbd76a8822f89a','artist_b9c83d1e156b29fbf522','venue_1e1d3b9a474f83d8593e','2018-06-11'),('concert_071e41b0564b7df468e6','artist_b9c83d1e156b29fbf522','venue_1e1d3b9a474f83d8593e','2021-08-27'),('concert_858082576a65c87dd40e','artist_b9c83d1e156b29fbf522','venue_1e1d3b9a474f83d8593e','2023-06-17'),('concert_ab1f0bc72442ddf36d53','artist_b9c83d1e156b29fbf522','venue_1e1d3b9a474f83d8593e','2023-06-18'),('concert_04db6b6a0e7f36046ab7','artist_b9c83d1e156b29fbf522','venue_1f88dd462c6fe24305d8','2015-10-29'),('concert_1a641c4db9a537e30f3c','artist_b9c83d1e156b29fbf522','venue_20a22981f336d2590f08','2021-09-07'),('concert_d8616417bf3c6c8d21fa','artist_b9c83d1e156b29fbf522','venue_27cbbf938c146df618b2','2016-06-20'),('concert_f1e4af5fc012c8149c36','artist_b9c83d1e156b29fbf522','venue_2b5194adc91fc15b29e9','2021-08-25'),('concert_2e8f7ffa5771767701b4','artist_b9c83d1e156b29fbf522','venue_2be6fe4a6adc24a7ea7c','2021-08-23'),('concert_f0ee3919e78167130f4f','artist_b9c83d1e156b29fbf522','venue_3549bb2c0108759e1e85','2015-11-18'),('concert_aa9a8c21af75ceafe175','artist_b9c83d1e156b29fbf522','venue_3ab50c62c14237009eca','2021-09-11'),('concert_5f2ed95b975b21b07cd8','artist_b9c83d1e156b29fbf522','venue_3ab681e100ff6a024676','2016-07-02'),('concert_c3988c357bc191e80738','artist_b9c83d1e156b29fbf522','venue_3ab681e100ff6a024676','2018-07-13'),('concert_48fd4aa2a1294d936d33','artist_b9c83d1e156b29fbf522','venue_3ab681e100ff6a024676','2018-07-14'),('concert_fef8e6f2a66b176465ac','artist_b9c83d1e156b29fbf522','venue_3ab681e100ff6a024676','2019-07-06'),('concert_f4f7b49527215f7e7e7c','artist_b9c83d1e156b29fbf522','venue_3ab681e100ff6a024676','2023-07-01'),('concert_9c383b53ccd50cdf9634','artist_b9c83d1e156b29fbf522','venue_3ab681e100ff6a024676','2023-07-02'),('concert_aeb15cf03afabf049967','artist_b9c83d1e156b29fbf522','venue_48bf7b28646ceb615b39','2021-09-02'),('concert_1428bac745bef00c1a35','artist_b9c83d1e156b29fbf522','venue_48bf7b28646ceb615b39','2021-09-03'),('concert_286750e1a155669aad3e','artist_b9c83d1e156b29fbf522','venue_4b81483ea18ee7bf0a40','2018-08-25'),('concert_89af22364d54215ecb1e','artist_b9c83d1e156b29fbf522','venue_65f313fd9d033e150c9c','2015-11-10'),('concert_f04fe90aac367aaddc7b','artist_b9c83d1e156b29fbf522','venue_69489425bfdbbbfc1d2b','2015-11-05'),('concert_703995bb510106da6211','artist_b9c83d1e156b29fbf522','venue_69ddfbff1d17daa0d646','2023-07-14'),('concert_dcc30bbb6016103eebd7','artist_b9c83d1e156b29fbf522','venue_69ddfbff1d17daa0d646','2023-07-15'),('concert_5b1bf4fe9fcba560189b','artist_b9c83d1e156b29fbf522','venue_69f7ec3ecb4c5c892e21','2018-02-27'),('concert_c5209564499fbbd68fae','artist_b9c83d1e156b29fbf522','venue_6a3b61ddbab8b2ebe086','2016-02-18'),('concert_2f54fb339a51b6a00780','artist_b9c83d1e156b29fbf522','venue_6e2292c48315a694b95e','2015-11-01'),('concert_1e4ac689dfaa30a9c809','artist_b9c83d1e156b29fbf522','venue_7b3e943a799f14dbb094','2015-11-14'),('concert_83638a6bb5108ea43cd9','artist_b9c83d1e156b29fbf522','venue_80facf5dcf19b911a43b','2024-05-24'),('concert_36dbc6fc878a36881b62','artist_b9c83d1e156b29fbf522','venue_80facf5dcf19b911a43b','2024-06-08'),('concert_8029e96d33ac38db5fef','artist_b9c83d1e156b29fbf522','venue_80facf5dcf19b911a43b','2024-06-18'),('concert_653164485ce3f02d0fca','artist_b9c83d1e156b29fbf522','venue_80facf5dcf19b911a43b','2024-07-05'),('concert_48db2881793d1fef582c','artist_b9c83d1e156b29fbf522','venue_80facf5dcf19b911a43b','2024-08-02'),('concert_2c2d018e0e161f7bfd5f','artist_b9c83d1e156b29fbf522','venue_80facf5dcf19b911a43b','2025-05-17'),('concert_a5b83ab7c7a51b0a4824','artist_b9c83d1e156b29fbf522','venue_822108555c61c8861f59','2017-11-16'),('concert_82cdffa15b5c43aef7ce','artist_b9c83d1e156b29fbf522','venue_89138bde7b6ba2c59edb','2019-06-12'),('concert_426ca2ed07d9641fa666','artist_b9c83d1e156b29fbf522','venue_99fe6044f612e182a974','2025-08-03'),('concert_79bfe77af1aafebdc0bd','artist_b9c83d1e156b29fbf522','venue_a1beff1859898bff9303','2016-06-10'),('concert_9da879186e01dab59486','artist_b9c83d1e156b29fbf522','venue_a322dd406e11ba516ece','2016-07-29'),('concert_c000d4f18cfef0fc98af','artist_b9c83d1e156b29fbf522','venue_a34382a478a45af8f319','2023-06-07'),('concert_636317bcc8bbd7427c47','artist_b9c83d1e156b29fbf522','venue_ad9d12daacdf4f6dabbf','2017-11-19'),('concert_86ed00d36333e8c927ab','artist_b9c83d1e156b29fbf522','venue_b6d2e0cf71a5d23c30c4','2018-06-19'),('concert_c09a4b1f33c2940e6aa0','artist_b9c83d1e156b29fbf522','venue_b75a78cfa2f63dc8684f','2021-09-11'),('concert_8ee096467aa84f824ab8','artist_b9c83d1e156b29fbf522','venue_bd0fb9c6837e6b9e26b8','2016-06-25'),('concert_a8518fc0140317a4ae15','artist_b9c83d1e156b29fbf522','venue_bd0fb9c6837e6b9e26b8','2018-06-15'),('concert_8fd9fce69b2574024aba','artist_b9c83d1e156b29fbf522','venue_bd0fb9c6837e6b9e26b8','2018-06-16'),('concert_ed23edb7196da4c32456','artist_b9c83d1e156b29fbf522','venue_bd0fb9c6837e6b9e26b8','2022-07-16'),('concert_e0097e6cb5411e4fe720','artist_b9c83d1e156b29fbf522','venue_bd0fb9c6837e6b9e26b8','2023-06-22'),('concert_64612a20df0dad13e241','artist_b9c83d1e156b29fbf522','venue_c36ac8b38cf1a116d20d','2019-01-19'),('concert_8e69afa9bc9d5a48d8e4','artist_b9c83d1e156b29fbf522','venue_cf73b87eb4cf488de24d','2016-07-09'),('concert_6aeb0efc8caef9714f42','artist_b9c83d1e156b29fbf522','venue_d1ad2016fca9c15a277c','2021-08-27'),('concert_960c79034fd970f9471d','artist_b9c83d1e156b29fbf522','venue_d4e8e44894fee4cdb26d','2023-06-07'),('concert_c219690d40ab3413b303','artist_b9c83d1e156b29fbf522','venue_e9a05097a188523b6468','2015-12-31'),('concert_099e4e8df13c93dd5122','artist_b9c83d1e156b29fbf522','venue_e9a05097a188523b6468','2019-12-27'),('concert_3421ae5e2b779d869f51','artist_b9c83d1e156b29fbf522','venue_eb1b028d79c4cb34e71e','2020-01-19'),('concert_a21a560e8838694f6ceb','artist_b9c83d1e156b29fbf522','venue_f5296cfcffee7e957551','2016-07-15'),('concert_0f9600d98d0d1785b4e1','artist_b9c83d1e156b29fbf522','venue_f5296cfcffee7e957551','2016-07-16'),('concert_16e4b26551516d576876','artist_b9c83d1e156b29fbf522','venue_f5296cfcffee7e957551','2017-06-18'),('concert_cb2341ea538a3809cbba','artist_b9c83d1e156b29fbf522','venue_f5296cfcffee7e957551','2023-06-25'),('concert_b24d7c1a1ce187f41563','artist_b9c83d1e156b29fbf522','venue_fd4d9ece6c13b6e56877','2017-07-01');
/*!40000 ALTER TABLE `concert` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `document`
--

DROP TABLE IF EXISTS `document`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `document` (
  `recording_id` varchar(64) NOT NULL,
  `concert_id` varchar(64) NOT NULL,
  PRIMARY KEY (`recording_id`),
  KEY `idx_document_concert_id` (`concert_id`),
  CONSTRAINT `fk_document_concert` FOREIGN KEY (`concert_id`) REFERENCES `concert` (`concert_id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_document_recording` FOREIGN KEY (`recording_id`) REFERENCES `recording` (`recording_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `document`
--

LOCK TABLES `document` WRITE;
/*!40000 ALTER TABLE `document` DISABLE KEYS */;
INSERT INTO `document` VALUES ('recording_450008e7850221f5af9a','concert_04db6b6a0e7f36046ab7'),('recording_815930a108dada40b177','concert_071e41b0564b7df468e6'),('recording_32bc0a2131ef575ea3e5','concert_099e4e8df13c93dd5122'),('recording_5419dfc69e5a7ece9f39','concert_0a21675be0bf584cd8b6'),('recording_78073e73fb2e8902409e','concert_0cf8a4fbd76a8822f89a'),('recording_f89e2051717542a5e91a','concert_0cf8a4fbd76a8822f89a'),('recording_efdaac43960efd4549c1','concert_0f9600d98d0d1785b4e1'),('recording_52765adbee6b70faf400','concert_1428bac745bef00c1a35'),('recording_ed18bc6c32cac03a1a1d','concert_16e4b26551516d576876'),('recording_a63d32fda7c453b1a5bd','concert_1a641c4db9a537e30f3c'),('recording_8d7b9f4cb545a980289e','concert_1e4ac689dfaa30a9c809'),('recording_f8520e62520bfa8d18b6','concert_286750e1a155669aad3e'),('recording_64203986e93b4cbcd2c9','concert_2c2d018e0e161f7bfd5f'),('recording_2d077e9e82cde3270118','concert_2e8f7ffa5771767701b4'),('recording_31465ceebc350e7e073e','concert_2e8f7ffa5771767701b4'),('recording_3d21143c9d8334c90afa','concert_2f54fb339a51b6a00780'),('recording_0ec0fa2c89eb2150232c','concert_3421ae5e2b779d869f51'),('recording_efda425f8677497fa460','concert_36dbc6fc878a36881b62'),('recording_133dfefb9dbbabee0577','concert_40f8b4f101432393e54c'),('recording_ec641b21549163bc931d','concert_426ca2ed07d9641fa666'),('recording_ae92f9262d4f04dab530','concert_48db2881793d1fef582c'),('recording_2d1753d25b6272708f6d','concert_48fd4aa2a1294d936d33'),('recording_615556cf340ebfb8c648','concert_48fd4aa2a1294d936d33'),('recording_e4ea848ae21f491ca069','concert_48fd4aa2a1294d936d33'),('recording_e80c4ddd54ff520e9113','concert_48fd4aa2a1294d936d33'),('recording_8f4ee3369eccfef25ac2','concert_5b1bf4fe9fcba560189b'),('recording_ebed615af9d61e35c6d0','concert_5f2ed95b975b21b07cd8'),('recording_8f40111aab682e7698c2','concert_636317bcc8bbd7427c47'),('recording_64e30612be41e384da4c','concert_64612a20df0dad13e241'),('recording_76395ad9edc185009efd','concert_64612a20df0dad13e241'),('recording_82c2dc97d0b8b4b0bd02','concert_653164485ce3f02d0fca'),('recording_29e27c3d5b58cd2b05fa','concert_6aeb0efc8caef9714f42'),('recording_2b10c9164dff58f1a95f','concert_703995bb510106da6211'),('recording_1296227b783164224fd4','concert_79bfe77af1aafebdc0bd'),('recording_35a984573d2322b295d3','concert_8029e96d33ac38db5fef'),('recording_0219d26e93b5ff70b4d8','concert_82cdffa15b5c43aef7ce'),('recording_39bf1afca7c1716e2657','concert_83638a6bb5108ea43cd9'),('recording_16ae4ea6f4d12a09fe20','concert_858082576a65c87dd40e'),('recording_16fb07e5f19bdc32dc4e','concert_858082576a65c87dd40e'),('recording_8184d2c78a151b960582','concert_858082576a65c87dd40e'),('recording_c102765216dbdb45654f','concert_858082576a65c87dd40e'),('recording_5c9e51ed3ef592504024','concert_86ed00d36333e8c927ab'),('recording_13f16081d28c2ab51dbc','concert_89af22364d54215ecb1e'),('recording_919db2955a97ce7bd4a5','concert_8e69afa9bc9d5a48d8e4'),('recording_94dbbb6808e62b327c7e','concert_8ee096467aa84f824ab8'),('recording_254e47510449630f2774','concert_8fd9fce69b2574024aba'),('recording_6d1d74785231d132bf28','concert_8fd9fce69b2574024aba'),('recording_dca768f550a74dd778bf','concert_960c79034fd970f9471d'),('recording_575772094a210e21e7f5','concert_9c383b53ccd50cdf9634'),('recording_6478914be7a1bacfd0ff','concert_9da879186e01dab59486'),('recording_0dee5b0279103fb11eec','concert_a21a560e8838694f6ceb'),('recording_c6a6c9391e08e98203b5','concert_a5b83ab7c7a51b0a4824'),('recording_f2e919143098290a9111','concert_a8518fc0140317a4ae15'),('recording_4dc06b74cf08f25ad24b','concert_aa9a8c21af75ceafe175'),('recording_14a7c6fb67a7e58fec9e','concert_ab1f0bc72442ddf36d53'),('recording_67555dd0ae7b1152517b','concert_aeb15cf03afabf049967'),('recording_08fd2e408c678c92cb25','concert_b24d7c1a1ce187f41563'),('recording_2428c28c33b4f143083b','concert_c000d4f18cfef0fc98af'),('recording_6ccced75100f616f9fd2','concert_c09a4b1f33c2940e6aa0'),('recording_ed1ee457d1cf57ae869b','concert_c219690d40ab3413b303'),('recording_32c9a5f9ade35ea80f17','concert_c3988c357bc191e80738'),('recording_e7bd2b045311c4d1305d','concert_c3988c357bc191e80738'),('recording_3ddf97de774e85691ea1','concert_c5209564499fbbd68fae'),('recording_020cd92a240d5cec1450','concert_cb2341ea538a3809cbba'),('recording_6d32ae52bd6114daa67e','concert_d8616417bf3c6c8d21fa'),('recording_7fee937a3634b3b0473d','concert_d8616417bf3c6c8d21fa'),('recording_d3356d5bd89f1552cb18','concert_d8616417bf3c6c8d21fa'),('recording_fb490ba003956fa14845','concert_dcc30bbb6016103eebd7'),('recording_eea9ee816e51aad9b4a7','concert_e0097e6cb5411e4fe720'),('recording_c203e62f6b6f26c5ee01','concert_e6e61698cc17601fcfef'),('recording_b50176504b5380b685b3','concert_ed23edb7196da4c32456'),('recording_4af68a51ce8f1dd96f9d','concert_f04fe90aac367aaddc7b'),('recording_48639d78d6a36d77b2dd','concert_f0ee3919e78167130f4f'),('recording_84a7fe26abf6c27b3974','concert_f1e4af5fc012c8149c36'),('recording_5f63894b43e404f244df','concert_f4f7b49527215f7e7e7c'),('recording_f12298ad1a776b9826b0','concert_fef8e6f2a66b176465ac');
/*!40000 ALTER TABLE `document` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `location`
--

DROP TABLE IF EXISTS `location`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `location` (
  `location_id` varchar(64) NOT NULL,
  `city` varchar(150) DEFAULT NULL,
  `state_or_region` varchar(150) DEFAULT NULL,
  `country` varchar(150) DEFAULT NULL,
  PRIMARY KEY (`location_id`),
  CONSTRAINT `chk_location_has_component` CHECK (`city` is not null and trim(`city`) <> '' or `state_or_region` is not null and trim(`state_or_region`) <> '' or `country` is not null and trim(`country`) <> '')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `location`
--

LOCK TABLES `location` WRITE;
/*!40000 ALTER TABLE `location` DISABLE KEYS */;
INSERT INTO `location` VALUES ('location_1d91a4aa4a1a498e170f','East Troy','WI',NULL),('location_6be3527adf42abfe2ef1','Cancun',NULL,'Mexico'),('location_8a17a225660a575274df','Bethel','NY',NULL),('location_ddbfda3d773a0ab5afa9','Mansfield','MA',NULL),('location_f7b642e3735fd601c913','Las Vegas','NV',NULL);
/*!40000 ALTER TABLE `location` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_location_validate_bi`
BEFORE INSERT ON `location`
FOR EACH ROW
BEGIN
    IF (
        (NEW.city IS NULL OR TRIM(NEW.city) = '')
        AND
        (NEW.state_or_region IS NULL OR TRIM(NEW.state_or_region) = '')
        AND
        (NEW.country IS NULL OR TRIM(NEW.country) = '')
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Location harus memiliki city, state_or_region, atau country.';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_location_validate_bu`
BEFORE UPDATE ON `location`
FOR EACH ROW
BEGIN
    IF (
        (NEW.city IS NULL OR TRIM(NEW.city) = '')
        AND
        (NEW.state_or_region IS NULL OR TRIM(NEW.state_or_region) = '')
        AND
        (NEW.country IS NULL OR TRIM(NEW.country) = '')
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Location harus memiliki city, state_or_region, atau country.';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `recording`
--

DROP TABLE IF EXISTS `recording`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `recording` (
  `recording_id` varchar(64) NOT NULL,
  `collection_id` varchar(64) NOT NULL,
  `archive_identifier` varchar(255) NOT NULL,
  `title` text NOT NULL,
  `item_url` varchar(768) NOT NULL,
  PRIMARY KEY (`recording_id`),
  UNIQUE KEY `uk_recording_archive_identifier` (`archive_identifier`),
  UNIQUE KEY `uk_recording_item_url` (`item_url`),
  KEY `idx_recording_collection_id` (`collection_id`),
  CONSTRAINT `fk_recording_collection` FOREIGN KEY (`collection_id`) REFERENCES `collection` (`collection_id`) ON UPDATE CASCADE,
  CONSTRAINT `chk_recording_archive_identifier_not_blank` CHECK (trim(`archive_identifier`) <> ''),
  CONSTRAINT `chk_recording_title_not_blank` CHECK (trim(`title`) <> ''),
  CONSTRAINT `chk_recording_item_url` CHECK (`item_url` like 'https://archive.org/details/%')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `recording`
--

LOCK TABLES `recording` WRITE;
/*!40000 ALTER TABLE `recording` DISABLE KEYS */;
INSERT INTO `recording` VALUES ('recording_020cd92a240d5cec1450','collection_50e65e0567fa69f2d209','deadco2023-06-25.mbhoka200.flac24','Dead & Company Live at Fenway Park on 2023-06-25','https://archive.org/details/deadco2023-06-25.mbhoka200.flac24'),('recording_0219d26e93b5ff70b4d8','collection_50e65e0567fa69f2d209','dac2019-06-12.AKGmix.flac16','Dead & Company Live at Ruoff Home Mortgage Music Center on 2019-06-12','https://archive.org/details/dac2019-06-12.AKGmix.flac16'),('recording_08fd2e408c678c92cb25','collection_50e65e0567fa69f2d209','deadco2017-07-01.sibert.c4card.flac16','Dead & Company Live at Wrigley Field on 2017-07-01','https://archive.org/details/deadco2017-07-01.sibert.c4card.flac16'),('recording_0dee5b0279103fb11eec','collection_50e65e0567fa69f2d209','deadandcompany2016-07-15.skm140.sunboy.flac24','Dead & Company Live at Fenway Park on 2016-07-15','https://archive.org/details/deadandcompany2016-07-15.skm140.sunboy.flac24'),('recording_0ec0fa2c89eb2150232c','collection_50e65e0567fa69f2d209','deadco2020-01-19','Dead & Company Live at Moon palace, Cancun Mexico on 2020-01-19','https://archive.org/details/deadco2020-01-19'),('recording_1296227b783164224fd4','collection_50e65e0567fa69f2d209','dc2016-06-10.dc2016-06-10.xyh5.aud.flac2496','Dead & Company Live at PNC Pavillion on 2016-06-10','https://archive.org/details/dc2016-06-10.dc2016-06-10.xyh5.aud.flac2496'),('recording_133dfefb9dbbabee0577','collection_50e65e0567fa69f2d209','dac2021-09-02.mbhoka200.akgck63.v3.flac16','Dead & Company Live at Great Woods a/k/a Xfinity Center on 2021-09-02','https://archive.org/details/dac2021-09-02.mbhoka200.akgck63.v3.flac16'),('recording_13f16081d28c2ab51dbc','collection_50e65e0567fa69f2d209','deadandcompany2015-11-10.skm140.sunboy.flac24','Dead & Company Live at DCU Center on 2015-11-10','https://archive.org/details/deadandcompany2015-11-10.skm140.sunboy.flac24'),('recording_14a7c6fb67a7e58fec9e','collection_50e65e0567fa69f2d209','deadandco2023-06-18.spyder9.flac16','Dead & Company Live at Saratoga Performing Arts Center on 2023-06-18','https://archive.org/details/deadandco2023-06-18.spyder9.flac16'),('recording_16ae4ea6f4d12a09fe20','collection_50e65e0567fa69f2d209','deadco2023-06-17.nak300s.carpenter.flac.2448','Dead & Company Live at Saratoga Preforming Arts Center on 2023-06-17','https://archive.org/details/deadco2023-06-17.nak300s.carpenter.flac.2448'),('recording_16fb07e5f19bdc32dc4e','collection_50e65e0567fa69f2d209','deadco2023-06-17.aud.se8.gravel.flac1648','Dead & Company Live at Saratoga Performing Arts Center on 2023-06-17','https://archive.org/details/deadco2023-06-17.aud.se8.gravel.flac1648'),('recording_2428c28c33b4f143083b','collection_50e65e0567fa69f2d209','dac2023-06-07.AKGmix.toaste.flac16','Dead & Company Live at Hollywood Casino Amphitheatre on 2023-06-07','https://archive.org/details/dac2023-06-07.AKGmix.toaste.flac16'),('recording_254e47510449630f2774','collection_50e65e0567fa69f2d209','deadandcompany2018-06-16.neumann_skm150.sunboy.flac24','Dead & Company Live at Citi Field on 2018-06-16','https://archive.org/details/deadandcompany2018-06-16.neumann_skm150.sunboy.flac24'),('recording_29e27c3d5b58cd2b05fa','collection_50e65e0567fa69f2d209','dac2021-08-27.AKGmultitrack.toaste.flac16','Dead & Company Live at DIY unmixed tracks - SPAC on 2021-08-27','https://archive.org/details/dac2021-08-27.AKGmultitrack.toaste.flac16'),('recording_2b10c9164dff58f1a95f','collection_50e65e0567fa69f2d209','deadco2023-07-14.sennmke4010.mbhoka200.flac24','Dead & Company Live at Oracle Park on 2023-07-14','https://archive.org/details/deadco2023-07-14.sennmke4010.mbhoka200.flac24'),('recording_2d077e9e82cde3270118','collection_50e65e0567fa69f2d209','deadco2021-08-23.153138.akg.c63.suraci.flac16','Dead & Company Live at Bethel Woods Center for the Arts, Bethel, NY on 2021-08-23','https://archive.org/details/deadco2021-08-23.153138.akg.c63.suraci.flac16'),('recording_2d1753d25b6272708f6d','collection_50e65e0567fa69f2d209','deadco2018-07-14.akg4channel.stearns.flac16','Dead & Company Live at Folsom Field on 2018-07-14','https://archive.org/details/deadco2018-07-14.akg4channel.stearns.flac16'),('recording_31465ceebc350e7e073e','collection_50e65e0567fa69f2d209','deadco2021-08-23.153199.nak700.jtny.flac16','Dead & Company Live at Bethel Woods Center for the Arts, Bethel, NY on 2021-08-23','https://archive.org/details/deadco2021-08-23.153199.nak700.jtny.flac16'),('recording_32bc0a2131ef575ea3e5','collection_50e65e0567fa69f2d209','deadco2019-12-27.DeadCo2019-12-27TheForum','Dead & Company Live at The Forum on 2019-12-27','https://archive.org/details/deadco2019-12-27.DeadCo2019-12-27TheForum'),('recording_32c9a5f9ade35ea80f17','collection_50e65e0567fa69f2d209','DeadCo2018-07-13.DeadCo2018-07-13.flac16','Dead & Company Live at Folsam Field on 2018-07-13','https://archive.org/details/DeadCo2018-07-13.DeadCo2018-07-13.flac16'),('recording_35a984573d2322b295d3','collection_50e65e0567fa69f2d209','deadco2024-06-18.HPE2024','Dead & Company Live at Sphere on 2024-06-18','https://archive.org/details/deadco2024-06-18.HPE2024'),('recording_39bf1afca7c1716e2657','collection_50e65e0567fa69f2d209','deadco2024-05-24.yt.lossy','Dead & Company Live at The Sphere, Las Vegas, NV on 2024-05-24','https://archive.org/details/deadco2024-05-24.yt.lossy'),('recording_3d21143c9d8334c90afa','collection_50e65e0567fa69f2d209','deadco2015-11-01.deadco2015-11-01flac24','Dead & Company Live at Madison Square Garden on 2015-11-01','https://archive.org/details/deadco2015-11-01.deadco2015-11-01flac24'),('recording_3ddf97de774e85691ea1','collection_50e65e0567fa69f2d209','dc2016-02-18.sbd','Dead & Company Live at Tonight Show with Jimmy Fallon on 2016-02-18','https://archive.org/details/dc2016-02-18.sbd'),('recording_450008e7850221f5af9a','collection_50e65e0567fa69f2d209','dead2015-10-29.neumannKM150.flac2496','Dead & Company Live at Times Union Center on 2015-10-29','https://archive.org/details/dead2015-10-29.neumannKM150.flac2496'),('recording_48639d78d6a36d77b2dd','collection_50e65e0567fa69f2d209','dac2015-11-18.nak300.flac16','Dead & Company Live at Bridgestone Arena on 2015-11-18','https://archive.org/details/dac2015-11-18.nak300.flac16'),('recording_4af68a51ce8f1dd96f9d','collection_50e65e0567fa69f2d209','DC2015-11-05.telefunken.ela.m.260.banaszewski.9624.flac','Dead & Company Live at Well\'s Fargo Center on 2015-11-05','https://archive.org/details/DC2015-11-05.telefunken.ela.m.260.banaszewski.9624.flac'),('recording_4dc06b74cf08f25ad24b','collection_50e65e0567fa69f2d209','dac2021-09-11.AKGmix.toaste.flac16','Dead & Company Live at Riverbend Music Center on 2021-09-11','https://archive.org/details/dac2021-09-11.AKGmix.toaste.flac16'),('recording_52765adbee6b70faf400','collection_50e65e0567fa69f2d209','DeadCo2021-09-03.travitz.litz.schoepsCMC64v.flac16','Dead & Company Live at Xfinity Center on 2021-09-03','https://archive.org/details/DeadCo2021-09-03.travitz.litz.schoepsCMC64v.flac16'),('recording_5419dfc69e5a7ece9f39','collection_50e65e0567fa69f2d209','dac2021-09-03.akgck63.v3.flac16','Dead & Company Live at Great Woods a/k/a Xfinity Center on 2021-09-03','https://archive.org/details/dac2021-09-03.akgck63.v3.flac16'),('recording_575772094a210e21e7f5','collection_50e65e0567fa69f2d209','deadco2023-07-02.fob-schoeps-mk41.zman.lee.165846.flac2444','Dead & Company Live at Folsom Field on 2023-07-02','https://archive.org/details/deadco2023-07-02.fob-schoeps-mk41.zman.lee.165846.flac2444'),('recording_5c9e51ed3ef592504024','collection_50e65e0567fa69f2d209','deadandcompany2018-06-19.neumann_skm140.sunboy.flac24','Dead & Company Live at Darien Lake Amphitheater on 2018-06-19','https://archive.org/details/deadandcompany2018-06-19.neumann_skm140.sunboy.flac24'),('recording_5f63894b43e404f244df','collection_50e65e0567fa69f2d209','deadco2023-07-01.EJL95','Dead & Company Live at Folsom Field on 2023-07-01','https://archive.org/details/deadco2023-07-01.EJL95'),('recording_615556cf340ebfb8c648','collection_50e65e0567fa69f2d209','deadandco2018-07-14.661.spyder9.flac16','Dead & Company Live at Folsom Field on 2018-07-14','https://archive.org/details/deadandco2018-07-14.661.spyder9.flac16'),('recording_64203986e93b4cbcd2c9','collection_50e65e0567fa69f2d209','deadco2025-05-17.vikrum','Dead & Company Live at The Sphere on 2025-05-17','https://archive.org/details/deadco2025-05-17.vikrum'),('recording_6478914be7a1bacfd0ff','collection_50e65e0567fa69f2d209','DAC.7.29.16','Dead & Company Live at Toyota Amphitheatre on 2016-07-29','https://archive.org/details/DAC.7.29.16'),('recording_64e30612be41e384da4c','collection_50e65e0567fa69f2d209','deadco2019-01-19','Dead & Company Live at Playing In The Sand on 2019-01-19','https://archive.org/details/deadco2019-01-19'),('recording_67555dd0ae7b1152517b','collection_50e65e0567fa69f2d209','deadco2021-09-02.153210.zoom.nick.flac16','Dead & Company Live at Xfinity Center, Mansfield, MA on 2021-09-02','https://archive.org/details/deadco2021-09-02.153210.zoom.nick.flac16'),('recording_6ccced75100f616f9fd2','collection_50e65e0567fa69f2d209','dac2021-09-11.AKGmultitrack.toaste.flac16','Dead & Company Live at DIY unmixed tracks - Riverbend on 2021-09-11','https://archive.org/details/dac2021-09-11.AKGmultitrack.toaste.flac16'),('recording_6d1d74785231d132bf28','collection_50e65e0567fa69f2d209','DeadCo2018-06-16.DeadCo2018-06-16_163.flac16','Dead & Company Live at Citi Field on 2018-06-16','https://archive.org/details/DeadCo2018-06-16.DeadCo2018-06-16_163.flac16'),('recording_6d32ae52bd6114daa67e','collection_50e65e0567fa69f2d209','deadandcompany2016-06-20.skm140.sunboy.flac16','Dead & Company Live at BB&T Pavilion on 2016-06-20','https://archive.org/details/deadandcompany2016-06-20.skm140.sunboy.flac16'),('recording_76395ad9edc185009efd','collection_50e65e0567fa69f2d209','deadandcompany2019-01-19.neumann_skm140.sunboy.flac16','Dead & Company Live at Playing In The Sand ~ Barcelo Maya Beach Resort on 2019-01-19','https://archive.org/details/deadandcompany2019-01-19.neumann_skm140.sunboy.flac16'),('recording_78073e73fb2e8902409e','collection_50e65e0567fa69f2d209','deadandcompany2018-06-11.neumann-skm140.sunboy.flac24','Dead & Company Live at Saratoga Performing Arts Center on 2018-06-11','https://archive.org/details/deadandcompany2018-06-11.neumann-skm140.sunboy.flac24'),('recording_7fee937a3634b3b0473d','collection_50e65e0567fa69f2d209','deadco2016-06-20.wklitz.schoepsMK41v.flac24','Dead & Company Live at BB&T Pavilion on 2016-06-20','https://archive.org/details/deadco2016-06-20.wklitz.schoepsMK41v.flac24'),('recording_815930a108dada40b177','collection_50e65e0567fa69f2d209','dac2021-08-27.AKGmix.toaste.flac16','Dead & Company Live at Saratoga Performing Arts Center on 2021-08-27','https://archive.org/details/dac2021-08-27.AKGmix.toaste.flac16'),('recording_8184d2c78a151b960582','collection_50e65e0567fa69f2d209','deadco2023-06-17.neumann_km150.sunboy.flac24','Dead & Company Live at Saratoga Performing Arts Center on 2023-06-17','https://archive.org/details/deadco2023-06-17.neumann_km150.sunboy.flac24'),('recording_82c2dc97d0b8b4b0bd02','collection_50e65e0567fa69f2d209','deadco2024-07-05.GD','Dead & Company Live at The Sphere on 2024-07-05','https://archive.org/details/deadco2024-07-05.GD'),('recording_84a7fe26abf6c27b3974','collection_50e65e0567fa69f2d209','dac2021-08-25.AKGmultitrack.toaste.flac16','Dead & Company Live at DIY unmixed tracks - Darien Lake on 2021-08-25','https://archive.org/details/dac2021-08-25.AKGmultitrack.toaste.flac16'),('recording_8d7b9f4cb545a980289e','collection_50e65e0567fa69f2d209','deadandco2015-11-14.edirol.spyder9.flac16','Dead & Company Live at Greensboro Coliseum on 2015-11-14','https://archive.org/details/deadandco2015-11-14.edirol.spyder9.flac16'),('recording_8f40111aab682e7698c2','collection_50e65e0567fa69f2d209','deadco2017-11-19.mbhoka200.v3.flac24','Dead & Company Live at TD Garden on 2017-11-19','https://archive.org/details/deadco2017-11-19.mbhoka200.v3.flac24'),('recording_8f4ee3369eccfef25ac2','collection_50e65e0567fa69f2d209','deadandcompany2018-02-27.skm140.sunboy.flac24','Dead & Company Live at Amway Center on 2018-02-27','https://archive.org/details/deadandcompany2018-02-27.skm140.sunboy.flac24'),('recording_919db2955a97ce7bd4a5','collection_50e65e0567fa69f2d209','deadco2016-07-09.136430.mk41.perks.flac16','Dead & Company Live at Alpine Valley Music Theater, East Troy, WI on 2016-07-09','https://archive.org/details/deadco2016-07-09.136430.mk41.perks.flac16'),('recording_94dbbb6808e62b327c7e','collection_50e65e0567fa69f2d209','deadandcompany2016-06-25.skm140.sunboy.flac24','Dead & Company Live at Citi-Field on 2016-06-25','https://archive.org/details/deadandcompany2016-06-25.skm140.sunboy.flac24'),('recording_a63d32fda7c453b1a5bd','collection_50e65e0567fa69f2d209','dac2021-09-07.AKGmultitrack.toaste.flac16','Dead & Company Live at DIY unmixed tracks - Blossom on 2021-09-07','https://archive.org/details/dac2021-09-07.AKGmultitrack.toaste.flac16'),('recording_ae92f9262d4f04dab530','collection_50e65e0567fa69f2d209','deadco2024-08-02.BD_Nak_700','Dead & Company Live at Sphere on 2024-08-02','https://archive.org/details/deadco2024-08-02.BD_Nak_700'),('recording_b50176504b5380b685b3','collection_50e65e0567fa69f2d209','DeadCo2022-07-16.pasternak.neumannKMR82i.flac24','Dead & Company Live at Citifield on 2022-07-16','https://archive.org/details/DeadCo2022-07-16.pasternak.neumannKMR82i.flac24'),('recording_c102765216dbdb45654f','collection_50e65e0567fa69f2d209','deadandco2023-06-17.spyder9.flac16','Dead & Company Live at Saratoga Performing Arts Center on 2023-06-17','https://archive.org/details/deadandco2023-06-17.spyder9.flac16'),('recording_c203e62f6b6f26c5ee01','collection_50e65e0567fa69f2d209','deadandcompany2016-06-21.skm140.sunboy.flac24','Dead & Company Live at Saratoga Performing Arts Center on 2016-06-21','https://archive.org/details/deadandcompany2016-06-21.skm140.sunboy.flac24'),('recording_c6a6c9391e08e98203b5','collection_50e65e0567fa69f2d209','DeadCo2017-11-16.litzenberger.schoepsMK41v.flac24192','Dead & Company Live at Wells Fargo Center on 2017-11-16','https://archive.org/details/DeadCo2017-11-16.litzenberger.schoepsMK41v.flac24192'),('recording_d3356d5bd89f1552cb18','collection_50e65e0567fa69f2d209','deadandcompany2016-06-20.skm140.sunboy.flac24','Dead & Company Live at BB&T Pavilion on 2016-06-20','https://archive.org/details/deadandcompany2016-06-20.skm140.sunboy.flac24'),('recording_dca768f550a74dd778bf','collection_50e65e0567fa69f2d209','deadco2023-06-07.SchoepsMK21-MixPre6ii_Flac24','Dead & Company Live at Hollywood Casino Amphitheater on 2023-06-07','https://archive.org/details/deadco2023-06-07.SchoepsMK21-MixPre6ii_Flac24'),('recording_e4ea848ae21f491ca069','collection_50e65e0567fa69f2d209','DeadAndCo2018-07-14.FolsomField.TelefunkenM60.9624','Dead & Company Live at Folsom Field on 2018-07-14','https://archive.org/details/DeadAndCo2018-07-14.FolsomField.TelefunkenM60.9624'),('recording_e7bd2b045311c4d1305d','collection_50e65e0567fa69f2d209','deadandco2018-07-13.set2e.CA14.flac16','Dead & Company Live at Folsom Field on 2018-07-13','https://archive.org/details/deadandco2018-07-13.set2e.CA14.flac16'),('recording_e80c4ddd54ff520e9113','collection_50e65e0567fa69f2d209','deadco2018-07-14.akg63.stearns.flac16','Dead & Company Live at Folsom Field on 2018-07-14','https://archive.org/details/deadco2018-07-14.akg63.stearns.flac16'),('recording_ebed615af9d61e35c6d0','collection_50e65e0567fa69f2d209','deadco2016-07-02.dpa.stankiewicz.flac1644','Dead & Company Live at Folsom Field on 2016-07-02','https://archive.org/details/deadco2016-07-02.dpa.stankiewicz.flac1644'),('recording_ec641b21549163bc931d','collection_50e65e0567fa69f2d209','deadandco2025-08-03.oktava.spyder9.flac16','Dead & Company Live at Polo Field - Golden Gate Park on 2025-08-03','https://archive.org/details/deadandco2025-08-03.oktava.spyder9.flac16'),('recording_ed18bc6c32cac03a1a1d','collection_50e65e0567fa69f2d209','deadco2017-06-18.mbhoka200.flac24','Dead & Company Live at Fenway Park on 2017-06-18','https://archive.org/details/deadco2017-06-18.mbhoka200.flac24'),('recording_ed1ee457d1cf57ae869b','collection_50e65e0567fa69f2d209','deadco2015-12-31.Deadco2015-12-31.2015-12-31Flac16','Dead & Company Live at The Forum on 2015-12-31','https://archive.org/details/deadco2015-12-31.Deadco2015-12-31.2015-12-31Flac16'),('recording_eea9ee816e51aad9b4a7','collection_50e65e0567fa69f2d209','deadco2023-06-22.omt8audmtx.perez.t-flac16','Dead & Company Live at Citi Field on 2023-06-22','https://archive.org/details/deadco2023-06-22.omt8audmtx.perez.t-flac16'),('recording_efda425f8677497fa460','collection_50e65e0567fa69f2d209','deadco2024-06-08.2024-06-08.unknown-mics.montanari.carpeneter.flac.2448','Dead & Company Live at The Sphere on 2024-06-08','https://archive.org/details/deadco2024-06-08.2024-06-08.unknown-mics.montanari.carpeneter.flac.2448'),('recording_efdaac43960efd4549c1','collection_50e65e0567fa69f2d209','deadandcompany2016-07-16.skm140.sunboy.flac24','Dead & Company Live at Fenway Park on 2016-07-16','https://archive.org/details/deadandcompany2016-07-16.skm140.sunboy.flac24'),('recording_f12298ad1a776b9826b0','collection_50e65e0567fa69f2d209','deadco2019-07-06.aud.flac24','Dead & Company Live at Folsom Field on 2019-07-06','https://archive.org/details/deadco2019-07-06.aud.flac24'),('recording_f2e919143098290a9111','collection_50e65e0567fa69f2d209','deadandcompany2018-06-15.neumann_skm150.sunboy.flac24','Dead & Company Live at Citi Field on 2018-06-15','https://archive.org/details/deadandcompany2018-06-15.neumann_skm150.sunboy.flac24'),('recording_f8520e62520bfa8d18b6','collection_50e65e0567fa69f2d209','dc2018-08-25.dc2018-08-25.vm44','Dead & Company Live at Lockn\' on 2018-08-25','https://archive.org/details/dc2018-08-25.dc2018-08-25.vm44'),('recording_f89e2051717542a5e91a','collection_50e65e0567fa69f2d209','DAC2018-06-11.SaratogaPerformingArtsCenter','Dead & Company Live at SPAC on 2018-06-11','https://archive.org/details/DAC2018-06-11.SaratogaPerformingArtsCenter'),('recording_fb490ba003956fa14845','collection_50e65e0567fa69f2d209','deadco2023-07-15.soundfield','Dead & Company Live at Oracle Park on 2023-07-15','https://archive.org/details/deadco2023-07-15.soundfield');
/*!40000 ALTER TABLE `recording` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_recording_url_bi`
BEFORE INSERT ON `recording`
FOR EACH ROW
BEGIN
    IF NEW.item_url <>
        CONCAT(
            'https://archive.org/details/',
            NEW.archive_identifier
        )
    THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'item_url recording tidak sesuai archive_identifier.';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_recording_url_bu`
BEFORE UPDATE ON `recording`
FOR EACH ROW
BEGIN
    IF NEW.item_url <>
        CONCAT(
            'https://archive.org/details/',
            NEW.archive_identifier
        )
    THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'item_url recording tidak sesuai archive_identifier.';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `venue`
--

DROP TABLE IF EXISTS `venue`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `venue` (
  `venue_id` varchar(64) NOT NULL,
  `location_id` varchar(64) DEFAULT NULL,
  `venue_name` varchar(255) NOT NULL,
  PRIMARY KEY (`venue_id`),
  KEY `idx_venue_location_id` (`location_id`),
  KEY `idx_venue_name` (`venue_name`),
  CONSTRAINT `fk_venue_location` FOREIGN KEY (`location_id`) REFERENCES `location` (`location_id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `chk_venue_name_not_blank` CHECK (trim(`venue_name`) <> '')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venue`
--

LOCK TABLES `venue` WRITE;
/*!40000 ALTER TABLE `venue` DISABLE KEYS */;
INSERT INTO `venue` VALUES ('venue_0834e967c516530875c2',NULL,'Great Woods a/k/a Xfinity Center'),('venue_1e1d3b9a474f83d8593e',NULL,'Saratoga Performing Arts Center'),('venue_1f88dd462c6fe24305d8',NULL,'Times Union Center'),('venue_20a22981f336d2590f08',NULL,'DIY unmixed tracks - Blossom'),('venue_27cbbf938c146df618b2',NULL,'BB&T Pavilion'),('venue_2b5194adc91fc15b29e9',NULL,'DIY unmixed tracks - Darien Lake'),('venue_2be6fe4a6adc24a7ea7c','location_8a17a225660a575274df','Bethel Woods Center for the Arts'),('venue_3549bb2c0108759e1e85',NULL,'Bridgestone Arena'),('venue_3ab50c62c14237009eca',NULL,'Riverbend Music Center'),('venue_3ab681e100ff6a024676',NULL,'Folsom Field'),('venue_48bf7b28646ceb615b39','location_ddbfda3d773a0ab5afa9','Xfinity Center'),('venue_4b81483ea18ee7bf0a40',NULL,'Lockn\''),('venue_65f313fd9d033e150c9c',NULL,'DCU Center'),('venue_69489425bfdbbbfc1d2b',NULL,'Well\'s Fargo Center'),('venue_69ddfbff1d17daa0d646',NULL,'Oracle Park'),('venue_69f7ec3ecb4c5c892e21',NULL,'Amway Center'),('venue_6a3b61ddbab8b2ebe086',NULL,'Tonight Show with Jimmy Fallon'),('venue_6e2292c48315a694b95e',NULL,'Madison Square Garden'),('venue_7b3e943a799f14dbb094',NULL,'Greensboro Coliseum'),('venue_80facf5dcf19b911a43b','location_f7b642e3735fd601c913','Sphere'),('venue_822108555c61c8861f59',NULL,'Wells Fargo Center'),('venue_89138bde7b6ba2c59edb',NULL,'Ruoff Home Mortgage Music Center'),('venue_99fe6044f612e182a974',NULL,'Polo Field - Golden Gate Park'),('venue_a1beff1859898bff9303',NULL,'PNC Pavilion'),('venue_a322dd406e11ba516ece',NULL,'Toyota Amphitheatre'),('venue_a34382a478a45af8f319',NULL,'Hollywood Casino Amphitheatre'),('venue_ad9d12daacdf4f6dabbf',NULL,'TD Garden'),('venue_b6d2e0cf71a5d23c30c4',NULL,'Darien Lake Amphitheater'),('venue_b75a78cfa2f63dc8684f',NULL,'DIY unmixed tracks - Riverbend'),('venue_bd0fb9c6837e6b9e26b8',NULL,'Citi Field'),('venue_c36ac8b38cf1a116d20d',NULL,'Barceló Maya'),('venue_cf73b87eb4cf488de24d','location_1d91a4aa4a1a498e170f','Alpine Valley Music Theater'),('venue_d1ad2016fca9c15a277c',NULL,'DIY unmixed tracks - SPAC'),('venue_d4e8e44894fee4cdb26d',NULL,'Hollywood Casino Amphitheater'),('venue_e9a05097a188523b6468',NULL,'The Forum'),('venue_eb1b028d79c4cb34e71e','location_6be3527adf42abfe2ef1','Moon Palace'),('venue_f5296cfcffee7e957551',NULL,'Fenway Park'),('venue_fd4d9ece6c13b6e56877',NULL,'Wrigley Field');
/*!40000 ALTER TABLE `venue` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-07-23 11:47:51
