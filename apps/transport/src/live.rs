//! Demand-driven preview. One authenticated long poll per frame, shared by all
//! subscribers. A frame is one JSON line followed by the JPEG it describes.
use crate::protocol::{MAX_RESPONSE, now_ms};
use anyhow::Result;
use futures_util::StreamExt;
use redis::{Client, aio::ConnectionManager};
use serde::Deserialize;
use std::time::Duration;
use tokio::time::{Instant, MissedTickBehavior, sleep, timeout};

#[derive(Deserialize)]
pub struct Frame {
    pub sequence: u64,
    captured: u64,
}

pub fn frame(bytes: &[u8]) -> Option<Frame> {
    if bytes.len() > MAX_RESPONSE {
        return None;
    }
    let end = bytes.iter().take(16_384).position(|&b| b == b'\n')?;
    let meta: Frame = serde_json::from_slice(&bytes[..end]).ok()?;
    let jpeg = &bytes[end + 1..];
    (now_ms().abs_diff(meta.captured) < 2_000
        && jpeg.starts_with(&[0xff, 0xd8])
        && jpeg.ends_with(&[0xff, 0xd9]))
    .then_some(meta)
}

pub async fn publish(
    client: Client,
    prefix: String,
    backend: String,
    token: String,
    metrics: crate::metrics::StreamStats,
) -> Result<()> {
    let http = reqwest::Client::builder()
        .timeout(Duration::from_secs(1))
        .redirect(reqwest::redirect::Policy::none())
        .build()?;
    let url = format!("{backend}/internal/frame");
    loop {
        let result: Result<()> = async {
            let mut subscriber = client.get_async_pubsub().await?;
            subscriber.subscribe(format!("{prefix}:watch")).await?;
            let mut connection = ConnectionManager::new(client.clone()).await?;
            let mut messages = subscriber.on_message();
            let mut until = Instant::now();
            let mut last = 0;
            let mut tick = tokio::time::interval(Duration::from_millis(10));
            tick.set_missed_tick_behavior(MissedTickBehavior::Skip);
            loop {
                tokio::select! {
                    message = messages.next() => {
                        let Some(message) = message else { anyhow::bail!("watch disconnected"); };
                        if message.get_payload_bytes() == b"live" {
                            until = Instant::now() + Duration::from_secs(7);
                        }
                    }
                    _ = tick.tick(), if Instant::now() < until => {
                        let Ok(response) = http.get(&url)
                            .query(&[("after",last), ("wait",1)]).basic_auth("organizer",Some(&token))
                            .send().await else { sleep(Duration::from_millis(200)).await; continue };
                        if response.status() == 204 { continue; }
                        if response.status() != 200 || response.content_length().is_none_or(|v| v > MAX_RESPONSE as u64) {
                            sleep(Duration::from_millis(200)).await;
                            continue;
                        }
                        let Ok(bytes) = response.bytes().await else { continue };
                        let Some(meta) = frame(&bytes) else { continue };
                        last = meta.sequence;
                        let viewers: usize = timeout(Duration::from_secs(2),redis::cmd("PUBLISH")
                            .arg(format!("{prefix}:frames")).arg(bytes.as_ref())
                            .query_async(&mut connection)).await??;
                        if viewers == 0 {
                            until = Instant::now();
                        } else {
                            metrics.published(bytes.len());
                        }
                    }
                }
            }
        }.await;
        if result.is_err() {
            metrics.disconnected();
            sleep(Duration::from_secs(1)).await;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn drops_stale_or_incomplete_images() {
        let mut b = format!("{{\"sequence\":7,\"captured\":{}}}\n", now_ms()).into_bytes();
        assert!(frame(&b).is_none());
        b.extend([0xff, 0xd8, 0xff, 0xd9]);
        assert_eq!(frame(&b).unwrap().sequence, 7);
        let mut stale = br#"{"sequence":8,"captured":1}"#.to_vec();
        stale.extend([b'\n', 0xff, 0xd8, 0xff, 0xd9]);
        assert!(frame(&stale).is_none());
    }
}
