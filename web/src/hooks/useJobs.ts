import { useEffect, useState } from "react";
import { listJobs, listVideos, listModels, engineHealth } from "@/api/endpoints";
import type { Job, Video, ModelInfo, EngineHealth } from "@/types";

export function useJobs(limit = 10, refreshMs = 5000) {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;
    const load = async () => {
      try {
        const data = await listJobs({ page: 1, page_size: limit });
        if (mounted) {
          setJobs(data.items);
          setLoading(false);
        }
      } catch {
        if (mounted) setLoading(false);
      }
    };
    load();
    const timer = setInterval(load, refreshMs);
    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, [limit, refreshMs]);

  return { jobs, loading };
}

export function useVideos(limit = 12) {
  const [videos, setVideos] = useState<Video[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;
    listVideos({ page: 1, page_size: limit })
      .then((data) => {
        if (mounted) {
          setVideos(data.items);
          setLoading(false);
        }
      })
      .catch(() => mounted && setLoading(false));
    return () => {
      mounted = false;
    };
  }, [limit]);

  return { videos, loading };
}

export function useModels() {
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [health, setHealth] = useState<EngineHealth[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([listModels(), engineHealth()])
      .then(([m, h]) => {
        setModels(m);
        setHealth(h);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, []);

  return { models, health, loading };
}
