//! Read-only Prometheus endpoint on a dedicated project Unix socket.
//! Only fixed metric names and typed numeric fields can reach the response.
use crate::protocol::MAX_RESPONSE;
use anyhow::{Result, ensure};
use axum::{Router, extract::State, http::header, response::IntoResponse, routing::get};
use serde::Deserialize;
use std::{
    fmt::Write,
    fs,
    io::ErrorKind,
    os::unix::fs::{FileTypeExt, PermissionsExt},
    path::PathBuf,
    sync::{
        Arc,
        atomic::{AtomicU64, Ordering::Relaxed},
    },
    time::Duration,
};
use tokio::net::{UnixListener, UnixStream};

#[derive(Default, Clone)]
pub(crate) struct StreamStats(Arc<Counters>);

#[derive(Default)]
struct Counters {
    frames: AtomicU64,
    bytes: AtomicU64,
    disconnects: AtomicU64,
}

impl StreamStats {
    pub fn published(&self, bytes: usize) {
        self.0.frames.fetch_add(1, Relaxed);
        self.0.bytes.fetch_add(bytes as u64, Relaxed);
    }

    pub fn disconnected(&self) {
        self.0.disconnects.fetch_add(1, Relaxed);
    }
}

#[derive(Deserialize)]
struct Status {
    fresh: bool,
    calibrated: bool,
    frame_age_seconds: Option<f64>,
    captured_frames: u64,
    processed_frames: u64,
    skipped_frames: u64,
    inference_ms: Option<f64>,
    detections: u64,
    session: Option<Session>,
}

#[derive(Deserialize)]
struct Session {
    occupancy: u64,
    incoming: u64,
    outgoing: u64,
    needs_reconciliation: bool,
}

#[derive(Clone)]
struct Exporter {
    client: reqwest::Client,
    url: String,
    token: String,
    stats: StreamStats,
}

impl Exporter {
    async fn status(&self) -> Result<Status> {
        let mut response = self
            .client
            .get(&self.url)
            .basic_auth("organizer", Some(&self.token))
            .send()
            .await?
            .error_for_status()?;
        let mut data = Vec::new();
        while let Some(chunk) = response.chunk().await? {
            ensure!(
                data.len() + chunk.len() <= MAX_RESPONSE,
                "Status response too large"
            );
            data.extend_from_slice(&chunk);
        }
        Ok(serde_json::from_slice(&data)?)
    }
}

fn render(stats: &StreamStats, status: Option<Status>) -> String {
    let mut text = String::with_capacity(3000);
    macro_rules! metric {
        ($kind:ident, $key:literal, $help:literal, $value:expr) => {
            writeln!(
                text,
                concat!(
                    "# HELP attendance_",
                    $key,
                    " ",
                    $help,
                    "\n# TYPE attendance_",
                    $key,
                    " ",
                    stringify!($kind),
                    "\nattendance_",
                    $key,
                    " {}"
                ),
                $value
            )
            .unwrap()
        };
    }
    metric!(
        counter,
        "stream_frames_published_total",
        "Live frames published to at least one Redis subscriber.",
        stats.0.frames.load(Relaxed)
    );
    metric!(
        counter,
        "stream_bytes_published_total",
        "Live packet bytes published once per frame before fan-out.",
        stats.0.bytes.load(Relaxed)
    );
    metric!(
        counter,
        "stream_disconnects_total",
        "Redis live publisher connection or subscription failures.",
        stats.0.disconnects.load(Relaxed)
    );
    metric!(
        gauge,
        "worker_up",
        "Whether the worker returned valid status on this scrape.",
        u8::from(status.is_some())
    );
    let Some(s) = status else { return text };
    metric!(
        gauge,
        "camera_fresh",
        "Whether the worker has a fresh processed frame.",
        u8::from(s.fresh)
    );
    metric!(
        gauge,
        "camera_calibrated",
        "Whether a counting boundary has been saved.",
        u8::from(s.calibrated)
    );
    metric!(
        counter,
        "camera_frames_captured_total",
        "Frames decoded since worker startup.",
        s.captured_frames
    );
    metric!(
        counter,
        "camera_frames_processed_total",
        "Frames analyzed since worker startup.",
        s.processed_frames
    );
    metric!(
        counter,
        "camera_frames_skipped_total",
        "Decoded frames skipped before analysis since worker startup.",
        s.skipped_frames
    );
    if let Some(age) = s.frame_age_seconds {
        metric!(
            gauge,
            "camera_frame_age_seconds",
            "Time since the last analyzed frame arrived at the worker.",
            age
        );
    }
    if s.fresh {
        metric!(
            gauge,
            "camera_detections",
            "Detections in the most recent fresh frame.",
            s.detections
        );
        if let Some(ms) = s.inference_ms {
            metric!(
                gauge,
                "camera_inference_seconds",
                "Detection and tracking duration for the latest fresh frame.",
                ms / 1000.0
            );
        }
    }
    metric!(
        gauge,
        "session_active",
        "Whether an attendance session is open.",
        u8::from(s.session.is_some())
    );
    // These can reset at session boundaries, including between two scrapes.
    if let Some(session) = s.session {
        metric!(
            gauge,
            "session_occupancy",
            "Estimated current occupancy in the open session.",
            session.occupancy
        );
        metric!(
            gauge,
            "session_entrances",
            "Entrances counted in the open session.",
            session.incoming
        );
        metric!(
            gauge,
            "session_exits",
            "Exits counted in the open session.",
            session.outgoing
        );
        metric!(
            gauge,
            "session_needs_reconciliation",
            "Whether the open session needs a headcount check.",
            u8::from(session.needs_reconciliation)
        );
    }
    text
}

async fn scrape(State(exporter): State<Exporter>) -> impl IntoResponse {
    let status = exporter.status().await.ok();
    (
        [
            (
                header::CONTENT_TYPE,
                "text/plain; version=0.0.4; charset=utf-8",
            ),
            (header::CACHE_CONTROL, "no-store"),
        ],
        render(&exporter.stats, status),
    )
}

pub(crate) async fn serve(
    path: PathBuf,
    stats: StreamStats,
    backend: String,
    token: String,
) -> Result<()> {
    ensure!(
        path.is_absolute(),
        "Metrics socket requires an absolute path"
    );
    // SIGTERM leaves the old socket on disk. Never unlink a file or live listener.
    if let Ok(metadata) = fs::symlink_metadata(&path) {
        ensure!(
            metadata.file_type().is_socket(),
            "Metrics path is not a socket"
        );
        match UnixStream::connect(&path).await {
            Err(e) if e.kind() == ErrorKind::ConnectionRefused => fs::remove_file(&path)?,
            Err(e) => return Err(e.into()),
            Ok(_) => anyhow::bail!("Metrics path is already in use"),
        }
    }
    let listener = UnixListener::bind(&path)?;
    fs::set_permissions(&path, fs::Permissions::from_mode(0o660))?;
    let client = reqwest::Client::builder()
        .no_proxy()
        .timeout(Duration::from_secs(2))
        .redirect(reqwest::redirect::Policy::none())
        .build()?;
    let app = Router::new()
        .route("/metrics", get(scrape))
        .with_state(Exporter {
            client,
            url: format!("{backend}/api/status"),
            token,
            stats,
        });
    axum::serve(listener, app).await?;
    Ok(())
}
