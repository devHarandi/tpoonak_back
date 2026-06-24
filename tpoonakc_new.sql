--
-- NOTE:
--
-- File paths need to be edited. Search for $$PATH$$ and
-- replace it with the path to the directory containing
-- the extracted data files.
--
--
-- PostgreSQL database dump
--

-- Dumped from database version 10.23
-- Dumped by pg_dump version 10.23

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE ONLY public.orders_orderpackage DROP CONSTRAINT orders_orderpackage_package_id_62beeb9e_fk_packages_package_id;
ALTER TABLE ONLY public.orders_orderpackage DROP CONSTRAINT orders_orderpackage_order_id_ae3fa795_fk_orders_order_id;
ALTER TABLE ONLY public.orders_orderimage DROP CONSTRAINT orders_orderimage_uploaded_by_id_4a435e53_fk_accounts_;
ALTER TABLE ONLY public.orders_orderimage DROP CONSTRAINT orders_orderimage_order_id_139d0fba_fk_orders_order_id;
ALTER TABLE ONLY public.orders_order DROP CONSTRAINT orders_order_vehicle_type_id_bd919fe7_fk_orders_vehicletype_id;
ALTER TABLE ONLY public.orders_order DROP CONSTRAINT orders_order_user_id_e9b59eb1_fk_accounts_customuser_id;
ALTER TABLE ONLY public.orders_order DROP CONSTRAINT orders_order_carrier_type_id_97f8c64a_fk_carriers_;
ALTER TABLE ONLY public.orders_order DROP CONSTRAINT orders_order_carrier_id_3cfb3f7a_fk_accounts_customuser_id;
ALTER TABLE ONLY public.orders_order DROP CONSTRAINT orders_order_address_id_0daf897b_fk_accounts_address_id;
ALTER TABLE ONLY public.django_admin_log DROP CONSTRAINT django_admin_log_user_id_c564eba6_fk_accounts_customuser_id;
ALTER TABLE ONLY public.django_admin_log DROP CONSTRAINT django_admin_log_content_type_id_c4bce8eb_fk_django_co;
ALTER TABLE ONLY public.auth_permission DROP CONSTRAINT auth_permission_content_type_id_2f476e4b_fk_django_co;
ALTER TABLE ONLY public.auth_group_permissions DROP CONSTRAINT auth_group_permissions_group_id_b120cbf9_fk_auth_group_id;
ALTER TABLE ONLY public.auth_group_permissions DROP CONSTRAINT auth_group_permissio_permission_id_84c5c92e_fk_auth_perm;
ALTER TABLE ONLY public.accounts_walletbalance DROP CONSTRAINT accounts_walletbalance_role_id_1f91a88c_fk_accounts_role_id;
ALTER TABLE ONLY public.accounts_walletbalance DROP CONSTRAINT accounts_walletbalan_user_id_65027ada_fk_accounts_;
ALTER TABLE ONLY public.accounts_verificationcode DROP CONSTRAINT accounts_verificatio_user_id_91ba36e2_fk_accounts_;
ALTER TABLE ONLY public.accounts_transaction DROP CONSTRAINT accounts_transaction_wallet_balance_id_6fad97a6_fk_accounts_;
ALTER TABLE ONLY public.accounts_profile DROP CONSTRAINT accounts_profile_user_id_49a85d32_fk_accounts_customuser_id;
ALTER TABLE ONLY public.accounts_profile_roles DROP CONSTRAINT accounts_profile_roles_role_id_7804d31c_fk_accounts_role_id;
ALTER TABLE ONLY public.accounts_profile_roles DROP CONSTRAINT accounts_profile_rol_profile_id_37478ac9_fk_accounts_;
ALTER TABLE ONLY public.accounts_address DROP CONSTRAINT accounts_address_user_id_c8c74ddf_fk_accounts_customuser_id;
DROP INDEX public.packages_package_name_00867446_like;
DROP INDEX public.orders_vehicletype_name_2a0cd613_like;
DROP INDEX public.orders_orderpackage_package_id_62beeb9e;
DROP INDEX public.orders_orderpackage_order_id_ae3fa795;
DROP INDEX public.orders_orderimage_uploaded_by_id_4a435e53;
DROP INDEX public.orders_orderimage_order_id_139d0fba;
DROP INDEX public.orders_order_vehicle_type_id_bd919fe7;
DROP INDEX public.orders_order_user_id_e9b59eb1;
DROP INDEX public.orders_order_carrier_type_id_97f8c64a;
DROP INDEX public.orders_order_carrier_id_3cfb3f7a;
DROP INDEX public.orders_order_address_id_0daf897b;
DROP INDEX public.django_session_session_key_c0390e0f_like;
DROP INDEX public.django_session_expire_date_a5c62663;
DROP INDEX public.django_admin_log_user_id_c564eba6;
DROP INDEX public.django_admin_log_content_type_id_c4bce8eb;
DROP INDEX public.carriers_carriertype_title_b3be78f3_like;
DROP INDEX public.auth_permission_content_type_id_2f476e4b;
DROP INDEX public.auth_group_permissions_permission_id_84c5c92e;
DROP INDEX public.auth_group_permissions_group_id_b120cbf9;
DROP INDEX public.auth_group_name_a6ea08ec_like;
DROP INDEX public.accounts_walletbalance_user_id_65027ada;
DROP INDEX public.accounts_walletbalance_role_id_1f91a88c;
DROP INDEX public.accounts_verificationcode_user_id_91ba36e2;
DROP INDEX public.accounts_transaction_wallet_balance_id_6fad97a6;
DROP INDEX public.accounts_role_name_2b60d248_like;
DROP INDEX public.accounts_profile_roles_role_id_7804d31c;
DROP INDEX public.accounts_profile_roles_profile_id_37478ac9;
DROP INDEX public.accounts_customuser_mobile_a211a2ea_like;
DROP INDEX public.accounts_address_user_id_c8c74ddf;
ALTER TABLE ONLY public.packages_package DROP CONSTRAINT packages_package_pkey;
ALTER TABLE ONLY public.packages_package DROP CONSTRAINT packages_package_name_key;
ALTER TABLE ONLY public.orders_vehicletype DROP CONSTRAINT orders_vehicletype_pkey;
ALTER TABLE ONLY public.orders_vehicletype DROP CONSTRAINT orders_vehicletype_name_key;
ALTER TABLE ONLY public.orders_systemsettings DROP CONSTRAINT orders_systemsettings_pkey;
ALTER TABLE ONLY public.orders_orderpackage DROP CONSTRAINT orders_orderpackage_pkey;
ALTER TABLE ONLY public.orders_orderimage DROP CONSTRAINT orders_orderimage_pkey;
ALTER TABLE ONLY public.orders_order DROP CONSTRAINT orders_order_pkey;
ALTER TABLE ONLY public.django_session DROP CONSTRAINT django_session_pkey;
ALTER TABLE ONLY public.django_migrations DROP CONSTRAINT django_migrations_pkey;
ALTER TABLE ONLY public.django_content_type DROP CONSTRAINT django_content_type_pkey;
ALTER TABLE ONLY public.django_content_type DROP CONSTRAINT django_content_type_app_label_model_76bd3d3b_uniq;
ALTER TABLE ONLY public.django_admin_log DROP CONSTRAINT django_admin_log_pkey;
ALTER TABLE ONLY public.carriers_carriertype DROP CONSTRAINT carriers_carriertype_title_key;
ALTER TABLE ONLY public.carriers_carriertype DROP CONSTRAINT carriers_carriertype_pkey;
ALTER TABLE ONLY public.auth_permission DROP CONSTRAINT auth_permission_pkey;
ALTER TABLE ONLY public.auth_permission DROP CONSTRAINT auth_permission_content_type_id_codename_01ab375a_uniq;
ALTER TABLE ONLY public.auth_group DROP CONSTRAINT auth_group_pkey;
ALTER TABLE ONLY public.auth_group_permissions DROP CONSTRAINT auth_group_permissions_pkey;
ALTER TABLE ONLY public.auth_group_permissions DROP CONSTRAINT auth_group_permissions_group_id_permission_id_0cd325b0_uniq;
ALTER TABLE ONLY public.auth_group DROP CONSTRAINT auth_group_name_key;
ALTER TABLE ONLY public.accounts_walletbalance DROP CONSTRAINT accounts_walletbalance_user_id_role_id_2513f840_uniq;
ALTER TABLE ONLY public.accounts_walletbalance DROP CONSTRAINT accounts_walletbalance_pkey;
ALTER TABLE ONLY public.accounts_verificationcode DROP CONSTRAINT accounts_verificationcode_pkey;
ALTER TABLE ONLY public.accounts_transaction DROP CONSTRAINT accounts_transaction_pkey;
ALTER TABLE ONLY public.accounts_role DROP CONSTRAINT accounts_role_pkey;
ALTER TABLE ONLY public.accounts_role DROP CONSTRAINT accounts_role_name_key;
ALTER TABLE ONLY public.accounts_profile DROP CONSTRAINT accounts_profile_user_id_key;
ALTER TABLE ONLY public.accounts_profile_roles DROP CONSTRAINT accounts_profile_roles_profile_id_role_id_fd7cc097_uniq;
ALTER TABLE ONLY public.accounts_profile_roles DROP CONSTRAINT accounts_profile_roles_pkey;
ALTER TABLE ONLY public.accounts_profile DROP CONSTRAINT accounts_profile_pkey;
ALTER TABLE ONLY public.accounts_customuser DROP CONSTRAINT accounts_customuser_pkey;
ALTER TABLE ONLY public.accounts_customuser DROP CONSTRAINT accounts_customuser_mobile_key;
ALTER TABLE ONLY public.accounts_address DROP CONSTRAINT accounts_address_pkey;
ALTER TABLE public.packages_package ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.orders_vehicletype ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.orders_systemsettings ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.orders_orderpackage ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.orders_orderimage ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.orders_order ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.django_migrations ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.django_content_type ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.django_admin_log ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.carriers_carriertype ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.auth_permission ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.auth_group_permissions ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.auth_group ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.accounts_walletbalance ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.accounts_verificationcode ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.accounts_transaction ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.accounts_role ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.accounts_profile_roles ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.accounts_profile ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.accounts_customuser ALTER COLUMN id DROP DEFAULT;
ALTER TABLE public.accounts_address ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE public.packages_package_id_seq;
DROP TABLE public.packages_package;
DROP SEQUENCE public.orders_vehicletype_id_seq;
DROP TABLE public.orders_vehicletype;
DROP SEQUENCE public.orders_systemsettings_id_seq;
DROP TABLE public.orders_systemsettings;
DROP SEQUENCE public.orders_orderpackage_id_seq;
DROP TABLE public.orders_orderpackage;
DROP SEQUENCE public.orders_orderimage_id_seq;
DROP TABLE public.orders_orderimage;
DROP SEQUENCE public.orders_order_id_seq;
DROP TABLE public.orders_order;
DROP TABLE public.django_session;
DROP SEQUENCE public.django_migrations_id_seq;
DROP TABLE public.django_migrations;
DROP SEQUENCE public.django_content_type_id_seq;
DROP TABLE public.django_content_type;
DROP SEQUENCE public.django_admin_log_id_seq;
DROP TABLE public.django_admin_log;
DROP SEQUENCE public.carriers_carriertype_id_seq;
DROP TABLE public.carriers_carriertype;
DROP SEQUENCE public.auth_permission_id_seq;
DROP TABLE public.auth_permission;
DROP SEQUENCE public.auth_group_permissions_id_seq;
DROP TABLE public.auth_group_permissions;
DROP SEQUENCE public.auth_group_id_seq;
DROP TABLE public.auth_group;
DROP SEQUENCE public.accounts_walletbalance_id_seq;
DROP TABLE public.accounts_walletbalance;
DROP SEQUENCE public.accounts_verificationcode_id_seq;
DROP TABLE public.accounts_verificationcode;
DROP SEQUENCE public.accounts_transaction_id_seq;
DROP TABLE public.accounts_transaction;
DROP SEQUENCE public.accounts_role_id_seq;
DROP TABLE public.accounts_role;
DROP SEQUENCE public.accounts_profile_roles_id_seq;
DROP TABLE public.accounts_profile_roles;
DROP SEQUENCE public.accounts_profile_id_seq;
DROP TABLE public.accounts_profile;
DROP SEQUENCE public.accounts_customuser_id_seq;
DROP TABLE public.accounts_customuser;
DROP SEQUENCE public.accounts_address_id_seq;
DROP TABLE public.accounts_address;
DROP EXTENSION plpgsql;
DROP SCHEMA public;
--
-- Name: public; Type: SCHEMA; Schema: -; Owner: postgres
--

CREATE SCHEMA public;


ALTER SCHEMA public OWNER TO postgres;

--
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: postgres
--

COMMENT ON SCHEMA public IS 'standard public schema';


--
-- Name: plpgsql; Type: EXTENSION; Schema: -; Owner: 
--

CREATE EXTENSION IF NOT EXISTS plpgsql WITH SCHEMA pg_catalog;


--
-- Name: EXTENSION plpgsql; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION plpgsql IS 'PL/pgSQL procedural language';


SET default_tablespace = '';

SET default_with_oids = false;

--
-- Name: accounts_address; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.accounts_address (
    id bigint NOT NULL,
    name character varying(100) NOT NULL,
    address text NOT NULL,
    latitude double precision NOT NULL,
    longitude double precision NOT NULL,
    is_default boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    user_id bigint NOT NULL,
    alley text NOT NULL,
    plate text NOT NULL
);


ALTER TABLE public.accounts_address OWNER TO tpoonakc_db;

--
-- Name: accounts_address_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.accounts_address_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.accounts_address_id_seq OWNER TO tpoonakc_db;

--
-- Name: accounts_address_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.accounts_address_id_seq OWNED BY public.accounts_address.id;


--
-- Name: accounts_customuser; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.accounts_customuser (
    id bigint NOT NULL,
    password character varying(128) NOT NULL,
    last_login timestamp with time zone,
    mobile character varying(15) NOT NULL,
    is_active boolean NOT NULL,
    is_staff boolean NOT NULL,
    is_superuser boolean NOT NULL,
    created_at timestamp with time zone NOT NULL
);


ALTER TABLE public.accounts_customuser OWNER TO tpoonakc_db;

--
-- Name: accounts_customuser_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.accounts_customuser_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.accounts_customuser_id_seq OWNER TO tpoonakc_db;

--
-- Name: accounts_customuser_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.accounts_customuser_id_seq OWNED BY public.accounts_customuser.id;


--
-- Name: accounts_profile; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.accounts_profile (
    id bigint NOT NULL,
    first_name character varying(100) NOT NULL,
    last_name character varying(100) NOT NULL,
    mobile character varying(15) NOT NULL,
    verified_phone boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    last_login timestamp with time zone,
    user_id bigint NOT NULL
);


ALTER TABLE public.accounts_profile OWNER TO tpoonakc_db;

--
-- Name: accounts_profile_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.accounts_profile_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.accounts_profile_id_seq OWNER TO tpoonakc_db;

--
-- Name: accounts_profile_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.accounts_profile_id_seq OWNED BY public.accounts_profile.id;


--
-- Name: accounts_profile_roles; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.accounts_profile_roles (
    id bigint NOT NULL,
    profile_id bigint NOT NULL,
    role_id bigint NOT NULL
);


ALTER TABLE public.accounts_profile_roles OWNER TO tpoonakc_db;

--
-- Name: accounts_profile_roles_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.accounts_profile_roles_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.accounts_profile_roles_id_seq OWNER TO tpoonakc_db;

--
-- Name: accounts_profile_roles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.accounts_profile_roles_id_seq OWNED BY public.accounts_profile_roles.id;


--
-- Name: accounts_role; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.accounts_role (
    id bigint NOT NULL,
    name character varying(50) NOT NULL
);


ALTER TABLE public.accounts_role OWNER TO tpoonakc_db;

--
-- Name: accounts_role_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.accounts_role_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.accounts_role_id_seq OWNER TO tpoonakc_db;

--
-- Name: accounts_role_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.accounts_role_id_seq OWNED BY public.accounts_role.id;


--
-- Name: accounts_transaction; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.accounts_transaction (
    id bigint NOT NULL,
    amount numeric(15,2) NOT NULL,
    transaction_type character varying(20) NOT NULL,
    description text,
    created_at timestamp with time zone NOT NULL,
    wallet_balance_id bigint NOT NULL
);


ALTER TABLE public.accounts_transaction OWNER TO tpoonakc_db;

--
-- Name: accounts_transaction_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.accounts_transaction_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.accounts_transaction_id_seq OWNER TO tpoonakc_db;

--
-- Name: accounts_transaction_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.accounts_transaction_id_seq OWNED BY public.accounts_transaction.id;


--
-- Name: accounts_verificationcode; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.accounts_verificationcode (
    id bigint NOT NULL,
    code character varying(6) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    expires_at timestamp with time zone NOT NULL,
    user_id bigint NOT NULL
);


ALTER TABLE public.accounts_verificationcode OWNER TO tpoonakc_db;

--
-- Name: accounts_verificationcode_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.accounts_verificationcode_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.accounts_verificationcode_id_seq OWNER TO tpoonakc_db;

--
-- Name: accounts_verificationcode_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.accounts_verificationcode_id_seq OWNED BY public.accounts_verificationcode.id;


--
-- Name: accounts_walletbalance; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.accounts_walletbalance (
    id bigint NOT NULL,
    balance numeric(15,2) NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    role_id bigint NOT NULL,
    user_id bigint NOT NULL
);


ALTER TABLE public.accounts_walletbalance OWNER TO tpoonakc_db;

--
-- Name: accounts_walletbalance_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.accounts_walletbalance_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.accounts_walletbalance_id_seq OWNER TO tpoonakc_db;

--
-- Name: accounts_walletbalance_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.accounts_walletbalance_id_seq OWNED BY public.accounts_walletbalance.id;


--
-- Name: auth_group; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.auth_group (
    id integer NOT NULL,
    name character varying(150) NOT NULL
);


ALTER TABLE public.auth_group OWNER TO tpoonakc_db;

--
-- Name: auth_group_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.auth_group_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.auth_group_id_seq OWNER TO tpoonakc_db;

--
-- Name: auth_group_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.auth_group_id_seq OWNED BY public.auth_group.id;


--
-- Name: auth_group_permissions; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.auth_group_permissions (
    id bigint NOT NULL,
    group_id integer NOT NULL,
    permission_id integer NOT NULL
);


ALTER TABLE public.auth_group_permissions OWNER TO tpoonakc_db;

--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.auth_group_permissions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.auth_group_permissions_id_seq OWNER TO tpoonakc_db;

--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.auth_group_permissions_id_seq OWNED BY public.auth_group_permissions.id;


--
-- Name: auth_permission; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.auth_permission (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    content_type_id integer NOT NULL,
    codename character varying(100) NOT NULL
);


ALTER TABLE public.auth_permission OWNER TO tpoonakc_db;

--
-- Name: auth_permission_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.auth_permission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.auth_permission_id_seq OWNER TO tpoonakc_db;

--
-- Name: auth_permission_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.auth_permission_id_seq OWNED BY public.auth_permission.id;


--
-- Name: carriers_carriertype; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.carriers_carriertype (
    id bigint NOT NULL,
    title character varying(100) NOT NULL,
    description text,
    is_active boolean NOT NULL,
    created_at timestamp with time zone NOT NULL
);


ALTER TABLE public.carriers_carriertype OWNER TO tpoonakc_db;

--
-- Name: carriers_carriertype_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.carriers_carriertype_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.carriers_carriertype_id_seq OWNER TO tpoonakc_db;

--
-- Name: carriers_carriertype_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.carriers_carriertype_id_seq OWNED BY public.carriers_carriertype.id;


--
-- Name: django_admin_log; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.django_admin_log (
    id integer NOT NULL,
    action_time timestamp with time zone NOT NULL,
    object_id text,
    object_repr character varying(200) NOT NULL,
    action_flag smallint NOT NULL,
    change_message text NOT NULL,
    content_type_id integer,
    user_id bigint NOT NULL,
    CONSTRAINT django_admin_log_action_flag_check CHECK ((action_flag >= 0))
);


ALTER TABLE public.django_admin_log OWNER TO tpoonakc_db;

--
-- Name: django_admin_log_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.django_admin_log_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.django_admin_log_id_seq OWNER TO tpoonakc_db;

--
-- Name: django_admin_log_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.django_admin_log_id_seq OWNED BY public.django_admin_log.id;


--
-- Name: django_content_type; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.django_content_type (
    id integer NOT NULL,
    app_label character varying(100) NOT NULL,
    model character varying(100) NOT NULL
);


ALTER TABLE public.django_content_type OWNER TO tpoonakc_db;

--
-- Name: django_content_type_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.django_content_type_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.django_content_type_id_seq OWNER TO tpoonakc_db;

--
-- Name: django_content_type_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.django_content_type_id_seq OWNED BY public.django_content_type.id;


--
-- Name: django_migrations; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.django_migrations (
    id bigint NOT NULL,
    app character varying(255) NOT NULL,
    name character varying(255) NOT NULL,
    applied timestamp with time zone NOT NULL
);


ALTER TABLE public.django_migrations OWNER TO tpoonakc_db;

--
-- Name: django_migrations_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.django_migrations_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.django_migrations_id_seq OWNER TO tpoonakc_db;

--
-- Name: django_migrations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.django_migrations_id_seq OWNED BY public.django_migrations.id;


--
-- Name: django_session; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.django_session (
    session_key character varying(40) NOT NULL,
    session_data text NOT NULL,
    expire_date timestamp with time zone NOT NULL
);


ALTER TABLE public.django_session OWNER TO tpoonakc_db;

--
-- Name: orders_order; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.orders_order (
    id bigint NOT NULL,
    is_same_day_delivery boolean NOT NULL,
    status character varying(50) NOT NULL,
    payment_status character varying(50) NOT NULL,
    description text,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    address_id bigint,
    carrier_id bigint,
    carrier_type_id bigint,
    user_id bigint NOT NULL,
    total_amount numeric(15,2) NOT NULL,
    carrier_type_text character varying(255),
    is_in_person_pickup boolean NOT NULL,
    vehicle_type_id bigint,
    collected_at timestamp with time zone
);


ALTER TABLE public.orders_order OWNER TO tpoonakc_db;

--
-- Name: orders_order_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.orders_order_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.orders_order_id_seq OWNER TO tpoonakc_db;

--
-- Name: orders_order_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.orders_order_id_seq OWNED BY public.orders_order.id;


--
-- Name: orders_orderimage; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.orders_orderimage (
    id bigint NOT NULL,
    image character varying(100) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    order_id bigint NOT NULL,
    uploaded_by_id bigint
);


ALTER TABLE public.orders_orderimage OWNER TO tpoonakc_db;

--
-- Name: orders_orderimage_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.orders_orderimage_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.orders_orderimage_id_seq OWNER TO tpoonakc_db;

--
-- Name: orders_orderimage_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.orders_orderimage_id_seq OWNED BY public.orders_orderimage.id;


--
-- Name: orders_orderpackage; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.orders_orderpackage (
    id bigint NOT NULL,
    quantity integer NOT NULL,
    packaging_quantity integer NOT NULL,
    order_id bigint NOT NULL,
    package_id bigint,
    CONSTRAINT orders_orderpackage_packaging_quantity_check CHECK ((packaging_quantity >= 0)),
    CONSTRAINT orders_orderpackage_quantity_check CHECK ((quantity >= 0))
);


ALTER TABLE public.orders_orderpackage OWNER TO tpoonakc_db;

--
-- Name: orders_orderpackage_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.orders_orderpackage_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.orders_orderpackage_id_seq OWNER TO tpoonakc_db;

--
-- Name: orders_orderpackage_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.orders_orderpackage_id_seq OWNED BY public.orders_orderpackage.id;


--
-- Name: orders_systemsettings; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.orders_systemsettings (
    id bigint NOT NULL,
    can_create_order boolean NOT NULL,
    image_slide1 character varying(100),
    image_slide2 character varying(100),
    image_slide3 character varying(100),
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


ALTER TABLE public.orders_systemsettings OWNER TO tpoonakc_db;

--
-- Name: orders_systemsettings_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.orders_systemsettings_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.orders_systemsettings_id_seq OWNER TO tpoonakc_db;

--
-- Name: orders_systemsettings_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.orders_systemsettings_id_seq OWNED BY public.orders_systemsettings.id;


--
-- Name: orders_vehicletype; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.orders_vehicletype (
    id bigint NOT NULL,
    name character varying(100) NOT NULL,
    description text,
    image character varying(100),
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


ALTER TABLE public.orders_vehicletype OWNER TO tpoonakc_db;

--
-- Name: orders_vehicletype_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.orders_vehicletype_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.orders_vehicletype_id_seq OWNER TO tpoonakc_db;

--
-- Name: orders_vehicletype_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.orders_vehicletype_id_seq OWNED BY public.orders_vehicletype.id;


--
-- Name: packages_package; Type: TABLE; Schema: public; Owner: tpoonakc_db
--

CREATE TABLE public.packages_package (
    id bigint NOT NULL,
    name character varying(100) NOT NULL,
    price numeric(10,2) NOT NULL,
    width double precision,
    height double precision,
    length double precision,
    is_active boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    packaging_price numeric(10,2)
);


ALTER TABLE public.packages_package OWNER TO tpoonakc_db;

--
-- Name: packages_package_id_seq; Type: SEQUENCE; Schema: public; Owner: tpoonakc_db
--

CREATE SEQUENCE public.packages_package_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.packages_package_id_seq OWNER TO tpoonakc_db;

--
-- Name: packages_package_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: tpoonakc_db
--

ALTER SEQUENCE public.packages_package_id_seq OWNED BY public.packages_package.id;


--
-- Name: accounts_address id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_address ALTER COLUMN id SET DEFAULT nextval('public.accounts_address_id_seq'::regclass);


--
-- Name: accounts_customuser id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_customuser ALTER COLUMN id SET DEFAULT nextval('public.accounts_customuser_id_seq'::regclass);


--
-- Name: accounts_profile id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile ALTER COLUMN id SET DEFAULT nextval('public.accounts_profile_id_seq'::regclass);


--
-- Name: accounts_profile_roles id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile_roles ALTER COLUMN id SET DEFAULT nextval('public.accounts_profile_roles_id_seq'::regclass);


--
-- Name: accounts_role id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_role ALTER COLUMN id SET DEFAULT nextval('public.accounts_role_id_seq'::regclass);


--
-- Name: accounts_transaction id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_transaction ALTER COLUMN id SET DEFAULT nextval('public.accounts_transaction_id_seq'::regclass);


--
-- Name: accounts_verificationcode id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_verificationcode ALTER COLUMN id SET DEFAULT nextval('public.accounts_verificationcode_id_seq'::regclass);


--
-- Name: accounts_walletbalance id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_walletbalance ALTER COLUMN id SET DEFAULT nextval('public.accounts_walletbalance_id_seq'::regclass);


--
-- Name: auth_group id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_group ALTER COLUMN id SET DEFAULT nextval('public.auth_group_id_seq'::regclass);


--
-- Name: auth_group_permissions id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_group_permissions ALTER COLUMN id SET DEFAULT nextval('public.auth_group_permissions_id_seq'::regclass);


--
-- Name: auth_permission id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_permission ALTER COLUMN id SET DEFAULT nextval('public.auth_permission_id_seq'::regclass);


--
-- Name: carriers_carriertype id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.carriers_carriertype ALTER COLUMN id SET DEFAULT nextval('public.carriers_carriertype_id_seq'::regclass);


--
-- Name: django_admin_log id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_admin_log ALTER COLUMN id SET DEFAULT nextval('public.django_admin_log_id_seq'::regclass);


--
-- Name: django_content_type id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_content_type ALTER COLUMN id SET DEFAULT nextval('public.django_content_type_id_seq'::regclass);


--
-- Name: django_migrations id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_migrations ALTER COLUMN id SET DEFAULT nextval('public.django_migrations_id_seq'::regclass);


--
-- Name: orders_order id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_order ALTER COLUMN id SET DEFAULT nextval('public.orders_order_id_seq'::regclass);


--
-- Name: orders_orderimage id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_orderimage ALTER COLUMN id SET DEFAULT nextval('public.orders_orderimage_id_seq'::regclass);


--
-- Name: orders_orderpackage id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_orderpackage ALTER COLUMN id SET DEFAULT nextval('public.orders_orderpackage_id_seq'::regclass);


--
-- Name: orders_systemsettings id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_systemsettings ALTER COLUMN id SET DEFAULT nextval('public.orders_systemsettings_id_seq'::regclass);


--
-- Name: orders_vehicletype id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_vehicletype ALTER COLUMN id SET DEFAULT nextval('public.orders_vehicletype_id_seq'::regclass);


--
-- Name: packages_package id; Type: DEFAULT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.packages_package ALTER COLUMN id SET DEFAULT nextval('public.packages_package_id_seq'::regclass);


--
-- Data for Name: accounts_address; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.accounts_address (id, name, address, latitude, longitude, is_default, created_at, user_id, alley, plate) FROM stdin;
\.
COPY public.accounts_address (id, name, address, latitude, longitude, is_default, created_at, user_id, alley, plate) FROM '$$PATH$$/3424.dat';

--
-- Data for Name: accounts_customuser; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.accounts_customuser (id, password, last_login, mobile, is_active, is_staff, is_superuser, created_at) FROM stdin;
\.
COPY public.accounts_customuser (id, password, last_login, mobile, is_active, is_staff, is_superuser, created_at) FROM '$$PATH$$/3426.dat';

--
-- Data for Name: accounts_profile; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.accounts_profile (id, first_name, last_name, mobile, verified_phone, created_at, last_login, user_id) FROM stdin;
\.
COPY public.accounts_profile (id, first_name, last_name, mobile, verified_phone, created_at, last_login, user_id) FROM '$$PATH$$/3428.dat';

--
-- Data for Name: accounts_profile_roles; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.accounts_profile_roles (id, profile_id, role_id) FROM stdin;
\.
COPY public.accounts_profile_roles (id, profile_id, role_id) FROM '$$PATH$$/3430.dat';

--
-- Data for Name: accounts_role; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.accounts_role (id, name) FROM stdin;
\.
COPY public.accounts_role (id, name) FROM '$$PATH$$/3432.dat';

--
-- Data for Name: accounts_transaction; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.accounts_transaction (id, amount, transaction_type, description, created_at, wallet_balance_id) FROM stdin;
\.
COPY public.accounts_transaction (id, amount, transaction_type, description, created_at, wallet_balance_id) FROM '$$PATH$$/3434.dat';

--
-- Data for Name: accounts_verificationcode; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.accounts_verificationcode (id, code, created_at, expires_at, user_id) FROM stdin;
\.
COPY public.accounts_verificationcode (id, code, created_at, expires_at, user_id) FROM '$$PATH$$/3436.dat';

--
-- Data for Name: accounts_walletbalance; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.accounts_walletbalance (id, balance, updated_at, role_id, user_id) FROM stdin;
\.
COPY public.accounts_walletbalance (id, balance, updated_at, role_id, user_id) FROM '$$PATH$$/3438.dat';

--
-- Data for Name: auth_group; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.auth_group (id, name) FROM stdin;
\.
COPY public.auth_group (id, name) FROM '$$PATH$$/3440.dat';

--
-- Data for Name: auth_group_permissions; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.auth_group_permissions (id, group_id, permission_id) FROM stdin;
\.
COPY public.auth_group_permissions (id, group_id, permission_id) FROM '$$PATH$$/3442.dat';

--
-- Data for Name: auth_permission; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.auth_permission (id, name, content_type_id, codename) FROM stdin;
\.
COPY public.auth_permission (id, name, content_type_id, codename) FROM '$$PATH$$/3444.dat';

--
-- Data for Name: carriers_carriertype; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.carriers_carriertype (id, title, description, is_active, created_at) FROM stdin;
\.
COPY public.carriers_carriertype (id, title, description, is_active, created_at) FROM '$$PATH$$/3446.dat';

--
-- Data for Name: django_admin_log; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.django_admin_log (id, action_time, object_id, object_repr, action_flag, change_message, content_type_id, user_id) FROM stdin;
\.
COPY public.django_admin_log (id, action_time, object_id, object_repr, action_flag, change_message, content_type_id, user_id) FROM '$$PATH$$/3448.dat';

--
-- Data for Name: django_content_type; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.django_content_type (id, app_label, model) FROM stdin;
\.
COPY public.django_content_type (id, app_label, model) FROM '$$PATH$$/3450.dat';

--
-- Data for Name: django_migrations; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.django_migrations (id, app, name, applied) FROM stdin;
\.
COPY public.django_migrations (id, app, name, applied) FROM '$$PATH$$/3452.dat';

--
-- Data for Name: django_session; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.django_session (session_key, session_data, expire_date) FROM stdin;
\.
COPY public.django_session (session_key, session_data, expire_date) FROM '$$PATH$$/3454.dat';

--
-- Data for Name: orders_order; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.orders_order (id, is_same_day_delivery, status, payment_status, description, created_at, updated_at, address_id, carrier_id, carrier_type_id, user_id, total_amount, carrier_type_text, is_in_person_pickup, vehicle_type_id, collected_at) FROM stdin;
\.
COPY public.orders_order (id, is_same_day_delivery, status, payment_status, description, created_at, updated_at, address_id, carrier_id, carrier_type_id, user_id, total_amount, carrier_type_text, is_in_person_pickup, vehicle_type_id, collected_at) FROM '$$PATH$$/3455.dat';

--
-- Data for Name: orders_orderimage; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.orders_orderimage (id, image, created_at, order_id, uploaded_by_id) FROM stdin;
\.
COPY public.orders_orderimage (id, image, created_at, order_id, uploaded_by_id) FROM '$$PATH$$/3457.dat';

--
-- Data for Name: orders_orderpackage; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.orders_orderpackage (id, quantity, packaging_quantity, order_id, package_id) FROM stdin;
\.
COPY public.orders_orderpackage (id, quantity, packaging_quantity, order_id, package_id) FROM '$$PATH$$/3459.dat';

--
-- Data for Name: orders_systemsettings; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.orders_systemsettings (id, can_create_order, image_slide1, image_slide2, image_slide3, created_at, updated_at) FROM stdin;
\.
COPY public.orders_systemsettings (id, can_create_order, image_slide1, image_slide2, image_slide3, created_at, updated_at) FROM '$$PATH$$/3461.dat';

--
-- Data for Name: orders_vehicletype; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.orders_vehicletype (id, name, description, image, created_at, updated_at) FROM stdin;
\.
COPY public.orders_vehicletype (id, name, description, image, created_at, updated_at) FROM '$$PATH$$/3463.dat';

--
-- Data for Name: packages_package; Type: TABLE DATA; Schema: public; Owner: tpoonakc_db
--

COPY public.packages_package (id, name, price, width, height, length, is_active, created_at, packaging_price) FROM stdin;
\.
COPY public.packages_package (id, name, price, width, height, length, is_active, created_at, packaging_price) FROM '$$PATH$$/3465.dat';

--
-- Name: accounts_address_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.accounts_address_id_seq', 417, true);


--
-- Name: accounts_customuser_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.accounts_customuser_id_seq', 254, true);


--
-- Name: accounts_profile_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.accounts_profile_id_seq', 254, true);


--
-- Name: accounts_profile_roles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.accounts_profile_roles_id_seq', 261, true);


--
-- Name: accounts_role_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.accounts_role_id_seq', 3, true);


--
-- Name: accounts_transaction_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.accounts_transaction_id_seq', 1, false);


--
-- Name: accounts_verificationcode_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.accounts_verificationcode_id_seq', 722, true);


--
-- Name: accounts_walletbalance_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.accounts_walletbalance_id_seq', 468, true);


--
-- Name: auth_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.auth_group_id_seq', 1, false);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.auth_group_permissions_id_seq', 1, false);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.auth_permission_id_seq', 76, true);


--
-- Name: carriers_carriertype_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.carriers_carriertype_id_seq', 1, true);


--
-- Name: django_admin_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.django_admin_log_id_seq', 1, false);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.django_content_type_id_seq', 19, true);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.django_migrations_id_seq', 39, true);


--
-- Name: orders_order_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.orders_order_id_seq', 1378, true);


--
-- Name: orders_orderimage_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.orders_orderimage_id_seq', 5, true);


--
-- Name: orders_orderpackage_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.orders_orderpackage_id_seq', 1565, true);


--
-- Name: orders_systemsettings_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.orders_systemsettings_id_seq', 1, true);


--
-- Name: orders_vehicletype_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.orders_vehicletype_id_seq', 2, true);


--
-- Name: packages_package_id_seq; Type: SEQUENCE SET; Schema: public; Owner: tpoonakc_db
--

SELECT pg_catalog.setval('public.packages_package_id_seq', 2, true);


--
-- Name: accounts_address accounts_address_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_address
    ADD CONSTRAINT accounts_address_pkey PRIMARY KEY (id);


--
-- Name: accounts_customuser accounts_customuser_mobile_key; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_customuser
    ADD CONSTRAINT accounts_customuser_mobile_key UNIQUE (mobile);


--
-- Name: accounts_customuser accounts_customuser_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_customuser
    ADD CONSTRAINT accounts_customuser_pkey PRIMARY KEY (id);


--
-- Name: accounts_profile accounts_profile_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile
    ADD CONSTRAINT accounts_profile_pkey PRIMARY KEY (id);


--
-- Name: accounts_profile_roles accounts_profile_roles_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile_roles
    ADD CONSTRAINT accounts_profile_roles_pkey PRIMARY KEY (id);


--
-- Name: accounts_profile_roles accounts_profile_roles_profile_id_role_id_fd7cc097_uniq; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile_roles
    ADD CONSTRAINT accounts_profile_roles_profile_id_role_id_fd7cc097_uniq UNIQUE (profile_id, role_id);


--
-- Name: accounts_profile accounts_profile_user_id_key; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile
    ADD CONSTRAINT accounts_profile_user_id_key UNIQUE (user_id);


--
-- Name: accounts_role accounts_role_name_key; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_role
    ADD CONSTRAINT accounts_role_name_key UNIQUE (name);


--
-- Name: accounts_role accounts_role_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_role
    ADD CONSTRAINT accounts_role_pkey PRIMARY KEY (id);


--
-- Name: accounts_transaction accounts_transaction_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_transaction
    ADD CONSTRAINT accounts_transaction_pkey PRIMARY KEY (id);


--
-- Name: accounts_verificationcode accounts_verificationcode_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_verificationcode
    ADD CONSTRAINT accounts_verificationcode_pkey PRIMARY KEY (id);


--
-- Name: accounts_walletbalance accounts_walletbalance_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_walletbalance
    ADD CONSTRAINT accounts_walletbalance_pkey PRIMARY KEY (id);


--
-- Name: accounts_walletbalance accounts_walletbalance_user_id_role_id_2513f840_uniq; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_walletbalance
    ADD CONSTRAINT accounts_walletbalance_user_id_role_id_2513f840_uniq UNIQUE (user_id, role_id);


--
-- Name: auth_group auth_group_name_key; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_name_key UNIQUE (name);


--
-- Name: auth_group_permissions auth_group_permissions_group_id_permission_id_0cd325b0_uniq; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_permission_id_0cd325b0_uniq UNIQUE (group_id, permission_id);


--
-- Name: auth_group_permissions auth_group_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_pkey PRIMARY KEY (id);


--
-- Name: auth_group auth_group_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_pkey PRIMARY KEY (id);


--
-- Name: auth_permission auth_permission_content_type_id_codename_01ab375a_uniq; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_codename_01ab375a_uniq UNIQUE (content_type_id, codename);


--
-- Name: auth_permission auth_permission_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_pkey PRIMARY KEY (id);


--
-- Name: carriers_carriertype carriers_carriertype_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.carriers_carriertype
    ADD CONSTRAINT carriers_carriertype_pkey PRIMARY KEY (id);


--
-- Name: carriers_carriertype carriers_carriertype_title_key; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.carriers_carriertype
    ADD CONSTRAINT carriers_carriertype_title_key UNIQUE (title);


--
-- Name: django_admin_log django_admin_log_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_pkey PRIMARY KEY (id);


--
-- Name: django_content_type django_content_type_app_label_model_76bd3d3b_uniq; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_app_label_model_76bd3d3b_uniq UNIQUE (app_label, model);


--
-- Name: django_content_type django_content_type_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_pkey PRIMARY KEY (id);


--
-- Name: django_migrations django_migrations_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_migrations
    ADD CONSTRAINT django_migrations_pkey PRIMARY KEY (id);


--
-- Name: django_session django_session_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_session
    ADD CONSTRAINT django_session_pkey PRIMARY KEY (session_key);


--
-- Name: orders_order orders_order_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_order
    ADD CONSTRAINT orders_order_pkey PRIMARY KEY (id);


--
-- Name: orders_orderimage orders_orderimage_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_orderimage
    ADD CONSTRAINT orders_orderimage_pkey PRIMARY KEY (id);


--
-- Name: orders_orderpackage orders_orderpackage_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_orderpackage
    ADD CONSTRAINT orders_orderpackage_pkey PRIMARY KEY (id);


--
-- Name: orders_systemsettings orders_systemsettings_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_systemsettings
    ADD CONSTRAINT orders_systemsettings_pkey PRIMARY KEY (id);


--
-- Name: orders_vehicletype orders_vehicletype_name_key; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_vehicletype
    ADD CONSTRAINT orders_vehicletype_name_key UNIQUE (name);


--
-- Name: orders_vehicletype orders_vehicletype_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_vehicletype
    ADD CONSTRAINT orders_vehicletype_pkey PRIMARY KEY (id);


--
-- Name: packages_package packages_package_name_key; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.packages_package
    ADD CONSTRAINT packages_package_name_key UNIQUE (name);


--
-- Name: packages_package packages_package_pkey; Type: CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.packages_package
    ADD CONSTRAINT packages_package_pkey PRIMARY KEY (id);


--
-- Name: accounts_address_user_id_c8c74ddf; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_address_user_id_c8c74ddf ON public.accounts_address USING btree (user_id);


--
-- Name: accounts_customuser_mobile_a211a2ea_like; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_customuser_mobile_a211a2ea_like ON public.accounts_customuser USING btree (mobile varchar_pattern_ops);


--
-- Name: accounts_profile_roles_profile_id_37478ac9; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_profile_roles_profile_id_37478ac9 ON public.accounts_profile_roles USING btree (profile_id);


--
-- Name: accounts_profile_roles_role_id_7804d31c; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_profile_roles_role_id_7804d31c ON public.accounts_profile_roles USING btree (role_id);


--
-- Name: accounts_role_name_2b60d248_like; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_role_name_2b60d248_like ON public.accounts_role USING btree (name varchar_pattern_ops);


--
-- Name: accounts_transaction_wallet_balance_id_6fad97a6; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_transaction_wallet_balance_id_6fad97a6 ON public.accounts_transaction USING btree (wallet_balance_id);


--
-- Name: accounts_verificationcode_user_id_91ba36e2; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_verificationcode_user_id_91ba36e2 ON public.accounts_verificationcode USING btree (user_id);


--
-- Name: accounts_walletbalance_role_id_1f91a88c; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_walletbalance_role_id_1f91a88c ON public.accounts_walletbalance USING btree (role_id);


--
-- Name: accounts_walletbalance_user_id_65027ada; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX accounts_walletbalance_user_id_65027ada ON public.accounts_walletbalance USING btree (user_id);


--
-- Name: auth_group_name_a6ea08ec_like; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX auth_group_name_a6ea08ec_like ON public.auth_group USING btree (name varchar_pattern_ops);


--
-- Name: auth_group_permissions_group_id_b120cbf9; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX auth_group_permissions_group_id_b120cbf9 ON public.auth_group_permissions USING btree (group_id);


--
-- Name: auth_group_permissions_permission_id_84c5c92e; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX auth_group_permissions_permission_id_84c5c92e ON public.auth_group_permissions USING btree (permission_id);


--
-- Name: auth_permission_content_type_id_2f476e4b; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX auth_permission_content_type_id_2f476e4b ON public.auth_permission USING btree (content_type_id);


--
-- Name: carriers_carriertype_title_b3be78f3_like; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX carriers_carriertype_title_b3be78f3_like ON public.carriers_carriertype USING btree (title varchar_pattern_ops);


--
-- Name: django_admin_log_content_type_id_c4bce8eb; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX django_admin_log_content_type_id_c4bce8eb ON public.django_admin_log USING btree (content_type_id);


--
-- Name: django_admin_log_user_id_c564eba6; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX django_admin_log_user_id_c564eba6 ON public.django_admin_log USING btree (user_id);


--
-- Name: django_session_expire_date_a5c62663; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX django_session_expire_date_a5c62663 ON public.django_session USING btree (expire_date);


--
-- Name: django_session_session_key_c0390e0f_like; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX django_session_session_key_c0390e0f_like ON public.django_session USING btree (session_key varchar_pattern_ops);


--
-- Name: orders_order_address_id_0daf897b; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_order_address_id_0daf897b ON public.orders_order USING btree (address_id);


--
-- Name: orders_order_carrier_id_3cfb3f7a; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_order_carrier_id_3cfb3f7a ON public.orders_order USING btree (carrier_id);


--
-- Name: orders_order_carrier_type_id_97f8c64a; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_order_carrier_type_id_97f8c64a ON public.orders_order USING btree (carrier_type_id);


--
-- Name: orders_order_user_id_e9b59eb1; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_order_user_id_e9b59eb1 ON public.orders_order USING btree (user_id);


--
-- Name: orders_order_vehicle_type_id_bd919fe7; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_order_vehicle_type_id_bd919fe7 ON public.orders_order USING btree (vehicle_type_id);


--
-- Name: orders_orderimage_order_id_139d0fba; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_orderimage_order_id_139d0fba ON public.orders_orderimage USING btree (order_id);


--
-- Name: orders_orderimage_uploaded_by_id_4a435e53; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_orderimage_uploaded_by_id_4a435e53 ON public.orders_orderimage USING btree (uploaded_by_id);


--
-- Name: orders_orderpackage_order_id_ae3fa795; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_orderpackage_order_id_ae3fa795 ON public.orders_orderpackage USING btree (order_id);


--
-- Name: orders_orderpackage_package_id_62beeb9e; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_orderpackage_package_id_62beeb9e ON public.orders_orderpackage USING btree (package_id);


--
-- Name: orders_vehicletype_name_2a0cd613_like; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX orders_vehicletype_name_2a0cd613_like ON public.orders_vehicletype USING btree (name varchar_pattern_ops);


--
-- Name: packages_package_name_00867446_like; Type: INDEX; Schema: public; Owner: tpoonakc_db
--

CREATE INDEX packages_package_name_00867446_like ON public.packages_package USING btree (name varchar_pattern_ops);


--
-- Name: accounts_address accounts_address_user_id_c8c74ddf_fk_accounts_customuser_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_address
    ADD CONSTRAINT accounts_address_user_id_c8c74ddf_fk_accounts_customuser_id FOREIGN KEY (user_id) REFERENCES public.accounts_customuser(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_profile_roles accounts_profile_rol_profile_id_37478ac9_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile_roles
    ADD CONSTRAINT accounts_profile_rol_profile_id_37478ac9_fk_accounts_ FOREIGN KEY (profile_id) REFERENCES public.accounts_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_profile_roles accounts_profile_roles_role_id_7804d31c_fk_accounts_role_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile_roles
    ADD CONSTRAINT accounts_profile_roles_role_id_7804d31c_fk_accounts_role_id FOREIGN KEY (role_id) REFERENCES public.accounts_role(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_profile accounts_profile_user_id_49a85d32_fk_accounts_customuser_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_profile
    ADD CONSTRAINT accounts_profile_user_id_49a85d32_fk_accounts_customuser_id FOREIGN KEY (user_id) REFERENCES public.accounts_customuser(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_transaction accounts_transaction_wallet_balance_id_6fad97a6_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_transaction
    ADD CONSTRAINT accounts_transaction_wallet_balance_id_6fad97a6_fk_accounts_ FOREIGN KEY (wallet_balance_id) REFERENCES public.accounts_walletbalance(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_verificationcode accounts_verificatio_user_id_91ba36e2_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_verificationcode
    ADD CONSTRAINT accounts_verificatio_user_id_91ba36e2_fk_accounts_ FOREIGN KEY (user_id) REFERENCES public.accounts_customuser(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_walletbalance accounts_walletbalan_user_id_65027ada_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_walletbalance
    ADD CONSTRAINT accounts_walletbalan_user_id_65027ada_fk_accounts_ FOREIGN KEY (user_id) REFERENCES public.accounts_customuser(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_walletbalance accounts_walletbalance_role_id_1f91a88c_fk_accounts_role_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.accounts_walletbalance
    ADD CONSTRAINT accounts_walletbalance_role_id_1f91a88c_fk_accounts_role_id FOREIGN KEY (role_id) REFERENCES public.accounts_role(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_group_permissions auth_group_permissio_permission_id_84c5c92e_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissio_permission_id_84c5c92e_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_group_permissions auth_group_permissions_group_id_b120cbf9_fk_auth_group_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_b120cbf9_fk_auth_group_id FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_permission auth_permission_content_type_id_2f476e4b_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_2f476e4b_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_admin_log django_admin_log_content_type_id_c4bce8eb_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_content_type_id_c4bce8eb_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_admin_log django_admin_log_user_id_c564eba6_fk_accounts_customuser_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_user_id_c564eba6_fk_accounts_customuser_id FOREIGN KEY (user_id) REFERENCES public.accounts_customuser(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_order orders_order_address_id_0daf897b_fk_accounts_address_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_order
    ADD CONSTRAINT orders_order_address_id_0daf897b_fk_accounts_address_id FOREIGN KEY (address_id) REFERENCES public.accounts_address(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_order orders_order_carrier_id_3cfb3f7a_fk_accounts_customuser_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_order
    ADD CONSTRAINT orders_order_carrier_id_3cfb3f7a_fk_accounts_customuser_id FOREIGN KEY (carrier_id) REFERENCES public.accounts_customuser(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_order orders_order_carrier_type_id_97f8c64a_fk_carriers_; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_order
    ADD CONSTRAINT orders_order_carrier_type_id_97f8c64a_fk_carriers_ FOREIGN KEY (carrier_type_id) REFERENCES public.carriers_carriertype(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_order orders_order_user_id_e9b59eb1_fk_accounts_customuser_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_order
    ADD CONSTRAINT orders_order_user_id_e9b59eb1_fk_accounts_customuser_id FOREIGN KEY (user_id) REFERENCES public.accounts_customuser(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_order orders_order_vehicle_type_id_bd919fe7_fk_orders_vehicletype_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_order
    ADD CONSTRAINT orders_order_vehicle_type_id_bd919fe7_fk_orders_vehicletype_id FOREIGN KEY (vehicle_type_id) REFERENCES public.orders_vehicletype(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_orderimage orders_orderimage_order_id_139d0fba_fk_orders_order_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_orderimage
    ADD CONSTRAINT orders_orderimage_order_id_139d0fba_fk_orders_order_id FOREIGN KEY (order_id) REFERENCES public.orders_order(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_orderimage orders_orderimage_uploaded_by_id_4a435e53_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_orderimage
    ADD CONSTRAINT orders_orderimage_uploaded_by_id_4a435e53_fk_accounts_ FOREIGN KEY (uploaded_by_id) REFERENCES public.accounts_customuser(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_orderpackage orders_orderpackage_order_id_ae3fa795_fk_orders_order_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_orderpackage
    ADD CONSTRAINT orders_orderpackage_order_id_ae3fa795_fk_orders_order_id FOREIGN KEY (order_id) REFERENCES public.orders_order(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: orders_orderpackage orders_orderpackage_package_id_62beeb9e_fk_packages_package_id; Type: FK CONSTRAINT; Schema: public; Owner: tpoonakc_db
--

ALTER TABLE ONLY public.orders_orderpackage
    ADD CONSTRAINT orders_orderpackage_package_id_62beeb9e_fk_packages_package_id FOREIGN KEY (package_id) REFERENCES public.packages_package(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: TABLE accounts_address; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.accounts_address TO tpoonakc_new;


--
-- Name: TABLE accounts_customuser; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.accounts_customuser TO tpoonakc_new;


--
-- Name: TABLE accounts_profile; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.accounts_profile TO tpoonakc_new;


--
-- Name: TABLE accounts_profile_roles; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.accounts_profile_roles TO tpoonakc_new;


--
-- Name: TABLE accounts_role; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.accounts_role TO tpoonakc_new;


--
-- Name: TABLE accounts_transaction; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.accounts_transaction TO tpoonakc_new;


--
-- Name: TABLE accounts_verificationcode; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.accounts_verificationcode TO tpoonakc_new;


--
-- Name: TABLE accounts_walletbalance; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.accounts_walletbalance TO tpoonakc_new;


--
-- Name: TABLE auth_group; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.auth_group TO tpoonakc_new;


--
-- Name: TABLE auth_group_permissions; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.auth_group_permissions TO tpoonakc_new;


--
-- Name: TABLE auth_permission; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.auth_permission TO tpoonakc_new;


--
-- Name: TABLE carriers_carriertype; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.carriers_carriertype TO tpoonakc_new;


--
-- Name: TABLE django_admin_log; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.django_admin_log TO tpoonakc_new;


--
-- Name: TABLE django_content_type; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.django_content_type TO tpoonakc_new;


--
-- Name: TABLE django_migrations; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.django_migrations TO tpoonakc_new;


--
-- Name: TABLE django_session; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.django_session TO tpoonakc_new;


--
-- Name: TABLE orders_order; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.orders_order TO tpoonakc_new;


--
-- Name: TABLE orders_orderimage; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.orders_orderimage TO tpoonakc_new;


--
-- Name: TABLE orders_orderpackage; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.orders_orderpackage TO tpoonakc_new;


--
-- Name: TABLE orders_systemsettings; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.orders_systemsettings TO tpoonakc_new;


--
-- Name: TABLE orders_vehicletype; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.orders_vehicletype TO tpoonakc_new;


--
-- Name: TABLE packages_package; Type: ACL; Schema: public; Owner: tpoonakc_db
--

GRANT ALL ON TABLE public.packages_package TO tpoonakc_new;


--
-- PostgreSQL database dump complete
--

